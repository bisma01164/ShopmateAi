# ShopMate AI - Capstone Project

An AI shopping assistant that answers only from verified knowledge documents and uses tools to check stock and place orders safely.

## Features
- Grounded Answers: Answers only from FAQs, Return Policy, Product Guide
- Tools: search_products, get_order_status, create_order, search_knowledge
- Safe Actions: Order only after user says Yes / Confirm
- Database: SQLite with products, orders, order_items tables
- Dashboard: Live stock and orders view
- Logs: Every tool call is shown in UI

## Tech Stack
- Python, Streamlit, Groq (openai/gpt-oss-20b), SQLite

## How to Run
1. pip install -r requirements.txt
2. Create .env file with GROQ_API_KEY=your_key
3. python -m streamlit run app.py

## Test Evidence
- TO1-TO10 tested - See Report.pdf for screenshots
- Temperature = 0 to prevent hallucination

## Author
Bisma - Capstone Project