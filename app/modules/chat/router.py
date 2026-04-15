import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.database.database import get_db
from app.database.models import Widget, Conversation
from app.schemas.schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/api/chat", tags=["Chat"])


async def get_ai_response(message: str, system_prompt: str, history: list, api_key: str | None = None) -> str:
    """Send message to Groq/OpenAI and get response."""
    key = api_key or settings.GROQ_API_KEY
    if not key:
        return "Ошибка: API-ключ не настроен. Обратитесь к администратору."

    messages = [{"role": "system", "content": system_prompt or "Ты — полезный ассистент."}]
    messages.extend(history[-10:])  # Last 10 messages for context
    messages.append({"role": "user", "content": message})

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={"model": "llama-3.3-70b-versatile", "messages": messages, "max_tokens": 1024},
        )

    if resp.status_code != 200:
        return "Извините, произошла ошибка. Попробуйте позже."

    data = resp.json()
    return data["choices"][0]["message"]["content"]


@router.post("/", response_model=ChatResponse,
             summary="Send a chat message",
             description="Send a message to the widget's AI agent. Returns the AI response with conversation context.")
async def send_message(req: ChatRequest, db: Session = Depends(get_db)):
    widget = db.query(Widget).filter(Widget.id == req.widget_id, Widget.is_active).first()
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found or inactive")

    # Find or create conversation
    conv = db.query(Conversation).filter(
        Conversation.widget_id == req.widget_id,
        Conversation.session_id == req.session_id,
    ).first()

    if not conv:
        conv = Conversation(widget_id=req.widget_id, session_id=req.session_id, messages=[])
        db.add(conv)

    # Save user message
    conv.messages.append({"role": "user", "content": req.message})

    # Get AI response
    reply = await get_ai_response(req.message, widget.system_prompt, conv.messages, widget.api_key)

    # Save AI response
    conv.messages.append({"role": "assistant", "content": reply})
    db.commit()
    db.refresh(conv)

    return ChatResponse(reply=reply, session_id=req.session_id, widget_id=req.widget_id)


@router.get("/public/{widget_id}.js",
            summary="Get widget JavaScript",
            description="Returns the embeddable JS widget script. This endpoint is public (no auth required).")
def get_widget_js(widget_id: str, db: Session = Depends(get_db)):
    widget = db.query(Widget).filter(Widget.id == widget_id, Widget.is_active).first()
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")

    # Generate minimal widget JS
    js = f"""
(function() {{
  var w = window, d = document;
  var btn = d.createElement('div');
  btn.style.cssText = 'position:fixed;{widget.position.split('-')[0]}:20px;{widget.position.split('-')[1]}:20px;width:60px;height:60px;border-radius:50%;background:{widget.primary_color};cursor:pointer;z-index:99999;display:flex;align-items:center;justify-content:center;color:#fff;font-size:24px;font-family:sans-serif;box-shadow:0 4px 12px rgba(0,0,0,0.15);';
  btn.innerHTML = '💬';
  btn.onclick = function() {{
    var chat = d.getElementById('flob-chat');
    if (chat) {{ chat.style.display = chat.style.display === 'none' ? 'flex' : 'none'; return; }}
    chat = d.createElement('div');
    chat.id = 'flob-chat';
    chat.style.cssText = 'position:fixed;{widget.position.split('-')[0]}:90px;{widget.position.split('-')[1]}:20px;width:380px;max-width:90vw;height:500px;max-height:70vh;background:#fff;border-radius:12px;box-shadow:0 8px 30px rgba(0,0,0,0.2);z-index:99999;display:flex;flex-direction:column;overflow:hidden;font-family:sans-serif;';
    chat.innerHTML = '<div style="background:{widget.primary_color};color:#fff;padding:16px;font-weight:bold;">{widget.name}</div><div id="flob-messages" style="flex:1;overflow-y:auto;padding:12px;"></div><div style="display:flex;padding:8px;border-top:1px solid #eee;"><input id="flob-input" style="flex:1;border:none;outline:none;padding:8px;" placeholder="{widget.welcome_message}" /><button id="flob-send" style="background:{widget.primary_color};color:#fff;border:none;padding:8px 16px;cursor:pointer;">→</button></div>';
    d.body.appendChild(chat);
    document.getElementById('flob-send').onclick = sendMessage;
    document.getElementById('flob-input').addEventListener('keypress', function(e) {{ if(e.key==='Enter') sendMessage(); }});
  }};
  d.body.appendChild(btn);

  var sessionId = 'sess_' + Math.random().toString(36).substr(2, 9);

  function sendMessage() {{
    var input = document.getElementById('flob-input');
    var messages = document.getElementById('flob-messages');
    if (!input.value.trim()) return;
    messages.innerHTML += '<div style="text-align:right;margin:4px 0;"><span style="background:{widget.primary_color};color:#fff;padding:8px 12px;border-radius:12px 12px 0 12px;display:inline-block;max-width:80%;">' + input.value + '</span></div>';
    var msg = input.value;
    input.value = '';
    fetch('/api/chat/', {{
      method: 'POST',
      headers: {{'Content-Type': 'application/json'}},
      body: JSON.stringify({{widget_id: '{widget_id}', session_id: sessionId, message: msg}})
    }}).then(r => r.json()).then(data => {{
      messages.innerHTML += '<div style="text-align:left;margin:4px 0;"><span style="background:#f0f0f0;padding:8px 12px;border-radius:12px 12px 12px 0;display:inline-block;max-width:80%;">' + data.reply + '</span></div>';
      messages.scrollTop = messages.scrollHeight;
    }});
  }}
}})();
"""
    return js
