# 🧬 Glycan Bio-Age Content Agent

AI-powered content creation using your glycan research library for targeted marketing across multiple professional audiences.

## 🚀 Quick Start for Founders

### 1. Download & Setup
```bash
# Clone this repository
git clone [YOUR-REPO-URL]
cd glycan-content-agent

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Add Your Documents
- Copy all your PDF/Word/PowerPoint files into the `documents/` folder
- The system supports: `.pdf`, `.docx`, `.pptx`
- Can handle 100+ documents automatically

### 3. Process Your Documents (One-Time Setup)
```bash
# Navigate to backend
cd backend

# Process all your documents (takes 2-5 minutes depending on library size)
python process_documents.py
```

This will:
- Extract text from all your documents
- Create searchable chunks
- Build AI embeddings for semantic search
- Store everything in a local database

### 4. Configure OpenAI API
1. Get API key from: https://platform.openai.com/api-keys
2. Edit `backend/knowledge_search.py`
3. Replace `"your-openai-key-here"` with your actual key on line 26

### 5. Start the AI Backend
```bash
# In the backend folder
python knowledge_search.py
```
✅ Server running at: http://localhost:5000

### 6. Use the Agent
- Open `index.html` in your browser
- Select target audience (Psychotherapists, Strength Trainers, etc.)
- Choose content format (Tweet, LinkedIn, Newsletter, etc.)
- Enter your content prompt
- Click "Generate Targeted Content"

## 🎯 Features

### 8 Target Audiences:
- 🧠 **Psychotherapists** - Therapy effectiveness, client outcomes
- 💪 **Strength Trainers** - Training optimization, recovery tracking  
- 🥗 **Nutritionists** - Metabolic health, dietary interventions
- 👨‍⚕️ **Physicians** - Preventive medicine, early detection
- 🌟 **Wellness Coaches** - Holistic health, lifestyle interventions
- 🔬 **Researchers** - Scientific applications, novel biomarkers
- ⚡ **Biohackers** - Self-optimization, quantified self metrics
- 🧴 **Anti-Aging Practitioners** - Treatment efficacy, age reversal

### 8 Content Formats:
- **Tweet** (280 chars) - Engaging, hashtag-optimized
- **LinkedIn Post** - Professional with data points
- **Reddit Post** - Community-focused discussions
- **Newsletter** - Scientific with citations
- **10-Second Video Script** - High-impact messaging
- **10-Minute Video Script** - Comprehensive with timing
- **Professional Email** - Clear value propositions
- **Blog Post Outline** - Detailed structure with research

### Smart Knowledge Base:
- **Semantic Search** - Finds relevant research automatically
- **Real Citations** - Shows which documents were used
- **Context-Aware** - Adapts to audience and format
- **Local & Private** - Your data stays on your computer

## 📊 How It Works

1. **Document Processing**: AI extracts and chunks all your research
2. **Semantic Search**: Finds relevant information for each prompt
3. **Audience Targeting**: Tailors message for specific professional groups
4. **Format Optimization**: Adapts content to platform requirements
5. **Citation Tracking**: Shows which research supports each claim

## 🛠️ Technical Details

- **Local AI Models**: Uses sentence-transformers (free, no API costs for search)
- **Vector Database**: ChromaDB for fast semantic search
- **Content Generation**: OpenAI GPT-4 for high-quality writing
- **Web Interface**: Clean, professional UI
- **Cross-Platform**: Works on Windows, Mac, Linux

## 📋 Troubleshooting

### "Knowledge base not available"
- Run `python process_documents.py` first
- Make sure documents are in the `documents/` folder
- Check that processing completed successfully

### "OpenAI API not configured"
- Add your OpenAI API key to `backend/knowledge_search.py`
- Make sure you have API credits available
- Test your API key at https://platform.openai.com

### "No relevant information found"
- Check that your documents contain relevant content
- Try different keywords in your prompt
- Ensure document processing completed without errors

### Connection errors
- Make sure backend server is running: `python knowledge_search.py`
- Check that port 5000 is not blocked by firewall
- Try refreshing the webpage

## 💡 Usage Tips

### Best Prompts:
- **Specific**: "How glycan testing helps psychotherapists track therapy effectiveness"
- **Benefit-focused**: "ROI benefits of biological age testing for strength trainers"
- **Audience-aware**: "Explain glycan biomarkers to physicians for preventive care"

### Content Strategy:
1. **Start broad** - Create foundational content explaining glycan testing
2. **Get specific** - Target each audience with their pain points
3. **Show value** - Focus on measurable benefits and outcomes
4. **Use data** - Let the AI pull specific research findings
5. **Be consistent** - Regular content builds authority

## 🔄 Updating Content

### Adding New Documents:
1. Drop new PDFs/docs in `documents/` folder
2. Run `python process_documents.py` again
3. Restart the backend server
4. New research will be automatically included

### Customizing Audiences:
- Edit the audience tags in `index.html`
- Update audience guidelines in `knowledge_search.py`
- Add new sample prompts for new audiences

## 📈 Scaling Your Content

### Content Calendar Ideas:
- **Monday**: Scientific insights (Researchers)
- **Tuesday**: Clinical applications (Physicians)
- **Wednesday**: Wellness trends (Coaches)
- **Thursday**: Training optimization (Trainers)
- **Friday**: Therapy outcomes (Psychotherapists)

### Cross-Platform Strategy:
- **Twitter**: Daily scientific insights
- **LinkedIn**: Weekly professional deep-dives
- **Reddit**: Community discussions
- **Newsletter**: Monthly research roundups
- **Videos**: Educational content series

## 🤝 Support

### Common Issues:
- **Slow processing**: Normal for 100+ documents (5-10 minutes)
- **Memory errors**: Try processing documents in smaller batches
- **API rate limits**: OpenAI has usage limits, spread out requests

### Getting Help:
- Check the terminal output for detailed error messages
- Review the `processed/` folder to see if text extraction worked
- Test the API endpoints at http://localhost:5000

### Contact:
For technical support or customization requests, please contact the developer.

## 📄 License

This project is designed for use by the glycan biological age testing company and its authorized marketing efforts.

---

**Built with ❤️ for advancing glycan-based biological age testing adoption across healthcare and wellness professionals.**