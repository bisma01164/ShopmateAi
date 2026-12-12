import os
from dotenv import load_dotenv
from groq import Groq
from tools import search_products, get_order_status, create_order, search_knowledge

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """
You are ShopMate AI, a helpful Inventory & Order Assistant for an online shop.

Rules:
1. For policy, delivery, return questions, first call search_knowledge.
2. For stock / product questions, call search_products.
3. For order status, call get_order_status.
4. For new order, NEVER create directly. First show summary (product, quantity, total) and ask: "Should I confirm this order?"
5. Only create order when user says Yes / Confirm.
6. Always mention the Source document name when you answer from knowledge base.
7. Be polite, short, and in English.
8. NEVER invent stock, price, or order status. If you don't know, say "I don't know, please check."
9. If answer is not in tools or knowledge base, say "This information is not available in my documents."
"""

def chat_with_agent(user_message, history):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for h in history:
        messages.append(h)
    messages.append({"role": "user", "content": user_message})

    tools = [
        {
            "type": "function",
            "function": {
                "name": "search_products",
                "description": "Search products and check stock",
                "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_order_status",
                "description": "Get order status by Order ID",
                "parameters": {"type": "object", "properties": {"order_id": {"type": "integer"}}, "required": ["order_id"]}
            }
        },
        {
            "type": "function",
            "function": {
                "name": "create_order",
                "description": "Create a new order. Only after user confirms.",
                "parameters": {"type": "object", "properties": {"customer_name": {"type": "string"}, "product_id": {"type": "integer"}, "quantity": {"type": "integer"}}, "required": ["customer_name", "product_id", "quantity"]}
            }
        },
        {
            "type": "function",
            "function": {
                "name": "search_knowledge",
                "description": "Search FAQs, Return Policy, Product Guide",
                "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}
            }
        },
    ]

    response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=messages,
    tools=tools,
    temperature=0
)

    msg = response.choices[0].message

    # If AI wants to use a tool
    if msg.tool_calls:
        tool_results = []
        for call in msg.tool_calls:
            name = call.function.name
            import json
            args = json.loads(call.function.arguments)
            if name == "search_products":
                result = search_products(args.get("query", ""))
            elif name == "get_order_status":
                result = get_order_status(args.get("order_id"))
            elif name == "create_order":
                result = create_order(args.get("customer_name"), args.get("product_id"), args.get("quantity"))
            elif name == "search_knowledge":
                result = search_knowledge(args.get("query", ""))
            else:
                result = "Unknown tool"
            tool_results.append(f"Tool: {name} | Result: {result}")

        # Send tool results back to AI for final answer
        messages.append({"role": "assistant", "content": msg.content or "", "tool_calls": msg.tool_calls})
        for i, call in enumerate(msg.tool_calls):
            messages.append({"role": "tool", "tool_call_id": call.id, "content": tool_results[i]})

        final = client.chat.completions.create(
              model="openai/gpt-oss-20b",
              messages=messages,
              tools=tools,
              temperature=0
)
        return final.choices[0].message.content, tool_results

    return msg.content, []