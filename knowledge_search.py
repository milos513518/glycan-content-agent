import chromadb
from sentence_transformers import SentenceTransformer
from openai import OpenAI
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

app = Flask(__name__)
CORS(app)

class KnowledgeSearch:
    def __init__(self):
        print("Loading AI models...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        print("Connecting to knowledge base...")
        try:
            self.client = chromadb.PersistentClient(path="../database")
            self.collection = self.client.get_collection("glycan_documents")
            doc_count = self.collection.count()
            print(f"Connected! Found {doc_count} document chunks in knowledge base")
            
            if doc_count == 0:
                print("Warning: Knowledge base is empty!")
                print("Please run 'python process_documents.py' first to index your documents")
                
        except Exception as e:
            print(f"Error connecting to database: {e}")
            print("Please run 'python process_documents.py' first to create the knowledge base")
            self.collection = None
        
        # Initialize OpenAI - reads from .env file
        print("Setting up OpenAI...")
        
        # Load environment variables from .env file
        load_dotenv("../.env")
        api_key = os.getenv("OPENAI_API_KEY")
        
        if not api_key:
            print("WARNING: OpenAI API key not found!")
            print("Please add OPENAI_API_KEY=your-key to the .env file")
            self.openai_client = None
        else:
            try:
                self.openai_client = OpenAI(api_key=api_key)
                print("OpenAI API connected successfully")
            except Exception as e:
                print(f"OpenAI API error: {e}")
                self.openai_client = None
    
    def search_knowledge(self, query, n_results=5):
        """Search for relevant document chunks"""
        if not self.collection:
            return {"error": "Knowledge base not available"}
            
        try:
            query_embedding = self.model.encode(query).tolist()
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )
            
            return results
            
        except Exception as e:
            print(f"Search error: {e}")
            return {"error": f"Search failed: {str(e)}"}
    
    def generate_content(self, audience, format_type, prompt):
        """Generate content using relevant knowledge"""
        
        if not self.openai_client:
            return {"error": "OpenAI API not configured. Please add your API key to the .env file"}
        
        if not self.collection:
            return {"error": "Knowledge base not available. Please run process_documents.py first"}
        
        print(f"Searching knowledge base for: {prompt[:100]}...")
        
        # Search for relevant information
        search_results = self.search_knowledge(prompt, n_results=5)
        
        if "error" in search_results:
            return search_results
        
        # Build context from search results
        context_parts = []
        sources = []
        
        if search_results.get('documents') and len(search_results['documents']) > 0:
            for doc, meta in zip(search_results['documents'][0], search_results['metadatas'][0]):
                if doc.strip():  # Only add non-empty documents
                    context_parts.append(f"From {meta['filename']}: {doc[:800]}...")  # Limit length
                    if meta['filename'] not in sources:
                        sources.append(meta['filename'])
        
        if not context_parts:
            return {"error": "No relevant information found in knowledge base"}
        
        context = "\n\n".join(context_parts)
        
        # Audience-specific guidelines
        audience_guidelines = {
            'psychotherapist': "Focus on therapy effectiveness, client outcomes, mental health applications, and professional credibility.",
            'strength-trainer': "Emphasize training optimization, recovery tracking, performance measurement, and client motivation.",
            'nutritionist': "Highlight metabolic health, dietary interventions, nutrition validation, and personalized approaches.",
            'physician': "Focus on preventive medicine, early detection, clinical applications, and patient care improvements.",
            'wellness-coach': "Emphasize holistic health, lifestyle interventions, client engagement, and comprehensive wellness.",
            'researcher': "Focus on scientific applications, research opportunities, novel biomarkers, and academic potential.",
            'biohacker': "Emphasize self-optimization, quantified self, experimental validation, and cutting-edge metrics.",
            'anti-aging': "Focus on treatment efficacy, age reversal, scientific validation, and measurable results."
        }
        
        # Format-specific guidelines
        format_guidelines = {
            'tweet': "Maximum 280 characters. Use engaging hooks, relevant hashtags (#BiologicalAge #Glycans #AntiAging). Make it shareable and impactful.",
            'linkedin': "Professional tone, 1-3 paragraphs with specific data points and credible insights. Include industry implications.",
            'reddit': "Conversational tone, detailed explanation, community-focused. Use appropriate emojis and encourage discussion.",
            'newsletter': "Scientific newsletter format with executive summary, key findings, research citations, and industry analysis.",
            'video10sec': "Punchy script for 10-second video. Maximum 25-30 words. High-impact, memorable message.",
            'video10min': "Comprehensive script with intro (0:00-1:00), main content sections, and strong conclusion (9:00-10:00). Include timing markers.",
            'email': "Professional email with compelling subject line, clear value proposition, and strong call-to-action.",
            'blog': "Detailed blog post structure with headers, key points, supporting research, and actionable insights."
        }
        
        # Create system prompt
        system_prompt = f"""
You are an expert content creator specializing in glycan-based biological age testing technology.

TARGET AUDIENCE: {audience.replace('-', ' ').title()}
AUDIENCE FOCUS: {audience_guidelines.get(audience, 'General health and wellness applications')}

CONTENT FORMAT: {format_type.title()}
FORMAT REQUIREMENTS: {format_guidelines.get(format_type, 'Create engaging, informative content')}

Use the following research context to create accurate, engaging content:

RESEARCH CONTEXT FROM DOCUMENTS:
{context}

INSTRUCTIONS:
1. Create content that is scientifically accurate and backed by the research provided
2. Tailor the message specifically for {audience.replace('-', ' ')} professionals
3. Use the exact format requirements for {format_type}
4. Include specific benefits relevant to the target audience
5. Make it engaging and actionable
6. If creating social media content, include relevant hashtags
7. Maintain professional credibility while being accessible

Create content that demonstrates clear value for {audience.replace('-', ' ')} professionals using glycan biological age testing.
"""
        
        try:
            print("Generating content with OpenAI...")
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1200,
                temperature=0.7
            )
            
            generated_content = response.choices[0].message.content
            
            print("Content generated successfully")
            
            return {
                "content": generated_content,
                "sources": sources,
                "audience": audience.replace('-', ' ').title(),
                "format": format_type.title()
            }
            
        except Exception as e:
            print(f"Content generation error: {e}")
            return {"error": f"Content generation failed: {str(e)}"}

# Flask API endpoints
print("Initializing Glycan Content API...")
knowledge_search = KnowledgeSearch()

@app.route('/', methods=['GET'])
def home():
    """API status endpoint"""
    db_status = "Connected" if knowledge_search.collection else "Not Available"
    openai_status = "Connected" if knowledge_search.openai_client else "Not Configured"
    
    doc_count = 0
    if knowledge_search.collection:
        try:
            doc_count = knowledge_search.collection.count()
        except:
            doc_count = "Error"
    
    return jsonify({
        "status": "Glycan Content API is running!",
        "knowledge_base": db_status,
        "document_chunks": doc_count,
        "openai_api": openai_status,
        "endpoints": {
            "/generate": "POST - Generate content",
            "/search": "POST - Search documents"
        }
    })

@app.route('/generate', methods=['POST'])
def generate_content():
    """Generate content endpoint"""
    try:
        data = request.json
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        audience = data.get('audience')
        format_type = data.get('format')
        prompt = data.get('prompt')
        
        if not all([audience, format_type, prompt]):
            return jsonify({"error": "Missing required fields: audience, format, prompt"}), 400
        
        print(f"Content request: {audience} | {format_type} | {prompt[:50]}...")
        
        result = knowledge_search.generate_content(
            audience=audience,
            format_type=format_type,
            prompt=prompt
        )
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result)
        
    except Exception as e:
        print(f"API error: {e}")
        return jsonify({"error": f"Server error: {str(e)}"}), 500

@app.route('/search', methods=['POST'])
def search_documents():
    """Search documents endpoint"""
    try:
        data = request.json
        query = data.get('query', '')
        
        if not query:
            return jsonify({"error": "Query is required"}), 400
        
        print(f"Document search: {query}")
        
        results = knowledge_search.search_knowledge(query, n_results=5)
        
        if "error" in results:
            return jsonify(results), 500
        
        return jsonify({
            "query": query,
            "results": results['documents'][0] if results.get('documents') else [],
            "sources": [meta['filename'] for meta in results['metadatas'][0]] if results.get('metadatas') else []
        })
        
    except Exception as e:
        print(f"Search error: {e}")
        return jsonify({"error": f"Search failed: {str(e)}"}), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("GLYCAN CONTENT API SERVER")
    print("="*60)
    print("Starting server at: http://localhost:5000")
    print("Open your index.html file in browser to use the agent")
    print("Press Ctrl+C to stop the server")
    print("="*60 + "\n")
    
    app.run(debug=True, port=5000, host='0.0.0.0')