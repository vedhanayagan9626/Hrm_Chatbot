from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from pydantic import BaseModel
import google.generativeai as genai
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from models import Base
import os
from typing import List, Dict, Any

# ----------------------------
# FastAPI App
# ----------------------------
app = FastAPI(title="HRM Chatbot", version="1.0.0")

# Mount static files (for CSS/JS if needed)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# ----------------------------
# Configuration
# ----------------------------
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
# DB_CONFIG = {
#     "host": "localhost",
#     "port": 5432,
#     "database": "HRM_System",
#     "user": "postgres",
#     "password": "your_password"
# }

# ----------------------------
# Setup Gemini
# ----------------------------
# genai.configure(api_key=GEMINI_API_KEY)

# ----------------------------
# Database Configuration
# ----------------------------
engine = create_engine(f"postgresql://neondb_owner:npg_7JcHCyeIMN1r@ep-summer-dew-adjnonsm-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require")

# Create all tables automatically
try:
    Base.metadata.create_all(engine)
    print("✅ Database initialized and tables created!")
except Exception as e:
    print(f"⚠️ Database initialization warning: {e}")

Session = sessionmaker(bind=engine)
session = Session()

# ----------------------------
# Pydantic Models
# ----------------------------
class ChatMessage(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: Any
    sql_query: str
    success: bool
    error: str = None

# ----------------------------
# Utility Functions
# ----------------------------
def run_query(sql: str) -> List[Dict] | str:
    """Execute SQL query and return results"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text(sql))
            try:
                rows = result.fetchall()
                return [dict(row._mapping) for row in rows]
            except Exception:
                conn.commit()
                return "Query executed successfully."
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

def get_schema() -> str:
    """Get database schema dynamically"""
    query = """
    SELECT table_name, column_name, data_type
    FROM information_schema.columns
    WHERE table_schema = 'public'
    ORDER BY table_name, ordinal_position
    """
    result = run_query(query)
    schema_text = ""
    for row in result:
        schema_text += f"Table {row['table_name']} has column {row['column_name']} ({row['data_type']})\n"
    return schema_text

def generate_sql_query(user_query: str, table_schema: str) -> str:
    """Generate SQL query using Gemini"""
    try:
        model = genai.GenerativeModel("models/gemini-1.5-flash")
        prompt = f"""
        You are a PostgreSQL expert. Based on the schema below, generate a valid SQL query.
        Follow these rules:
        1. Output ONLY the SQL query, no explanations
        2. Use proper PostgreSQL syntax
        3. Only query tables that exist in the schema
        4. Use appropriate WHERE clauses when filtering data
        
        Schema:
        {table_schema}
        
        User request:
        {user_query}
        
        SQL Query:
        """
        response = model.generate_content(prompt)
        return response.text.strip().strip('```').replace('sql\n', '').replace('\n```', '')
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini API error: {str(e)}")

def chat_with_db(user_input: str) -> ChatResponse:
    """Main chat function"""
    try:
        schema = get_schema()
        sql_query = generate_sql_query(user_input, schema)
        
        # Basic SQL injection protection - only allow SELECT queries in demo
        if not sql_query.upper().strip().startswith('SELECT'):
            return ChatResponse(
                response="Only SELECT queries are allowed for security reasons.",
                sql_query=sql_query,
                success=False,
                error="Only SELECT queries permitted"
            )
        
        result = run_query(sql_query)
        return ChatResponse(
            response=result,
            sql_query=sql_query,
            success=True
        )
    except Exception as e:
        return ChatResponse(
            response=None,
            sql_query="",
            success=False,
            error=str(e)
        )

# ----------------------------
# API Routes
# ----------------------------
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serve the main chat interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(chat_message: ChatMessage):
    """Chat endpoint that processes user queries"""
    if not chat_message.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    return chat_with_db(chat_message.message)

@app.get("/schema")
async def get_database_schema():
    """Get database schema (for debugging)"""
    schema = get_schema()
    return {"schema": schema}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "HRM Chatbot"}

# ----------------------------
# Run the application
# ----------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)