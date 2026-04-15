from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import Widget, User
from app.schemas.schemas import WidgetCreate, WidgetUpdate, WidgetResponse, EmbedScript
from app.modules.auth.router import get_current_user

router = APIRouter(prefix="/api/widgets", tags=["Widgets"])


@router.post("/", response_model=WidgetResponse, status_code=201,
             summary="Create a widget",
             description="Create a new AI chat widget. Returns widget config and embed script.")
def create_widget(data: WidgetCreate, db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    widget = Widget(
        owner_id=user.id,
        name=data.name,
        agent_type=data.agent_type,
        system_prompt=data.system_prompt,
        welcome_message=data.welcome_message,
        primary_color=data.primary_color,
        position=data.position,
        api_key=data.api_key,
    )
    db.add(widget)
    db.commit()
    db.refresh(widget)
    return widget


@router.get("/", response_model=list[WidgetResponse],
            summary="List all widgets",
            description="Returns all widgets owned by the authenticated user.")
def list_widgets(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Widget).filter(Widget.owner_id == user.id).all()


@router.get("/{widget_id}", response_model=WidgetResponse,
            summary="Get widget details",
            description="Returns configuration for a specific widget.")
def get_widget(widget_id: str, db: Session = Depends(get_db),
              user: User = Depends(get_current_user)):
    widget = db.query(Widget).filter(Widget.id == widget_id, Widget.owner_id == user.id).first()
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")
    return widget


@router.patch("/{widget_id}", response_model=WidgetResponse,
              summary="Update widget",
              description="Update widget configuration (colors, prompt, etc).")
def update_widget(widget_id: str, data: WidgetUpdate, db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    widget = db.query(Widget).filter(Widget.id == widget_id, Widget.owner_id == user.id).first()
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(widget, key, value)

    db.commit()
    db.refresh(widget)
    return widget


@router.delete("/{widget_id}", status_code=204,
               summary="Delete widget",
               description="Permanently delete a widget and its conversations.")
def delete_widget(widget_id: str, db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    widget = db.query(Widget).filter(Widget.id == widget_id, Widget.owner_id == user.id).first()
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")
    db.delete(widget)
    db.commit()


@router.get("/{widget_id}/embed", response_model=EmbedScript,
            summary="Get embed script",
            description="Returns the JavaScript snippet to embed the widget on a website.")
def get_embed_script(widget_id: str, db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    widget = db.query(Widget).filter(Widget.id == widget_id, Widget.owner_id == user.id).first()
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")

    script = f'<script src="https://your-domain.com/widget/{widget.id}.js" async></script>'
    return EmbedScript(widget_id=widget_id, script=script)
