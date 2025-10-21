from fastapi import FastAPI, Depends, HTTPException;
from schemas import Todo as TodoSchema;
from schemas import TodoCreate;
from sqlalchemy.orm import Session;
from database import SessionLocal,engine,Base
from models import Todo
Base.metadata.create_all(bind = engine)
app = FastAPI()
#Dependency for DB Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#POST - Create TODO 
@app.post("/todos",response_model=TodoSchema)
def create(todo: TodoCreate, db: Session = Depends(get_db)):
    db_todo = Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

#GET - Get all TODOs
@app.get("/todos",response_model=list[TodoSchema])
def get_all(db: Session = Depends(get_db)):
    return db.query(Todo).all()

#GET - Get a TODO by ID
@app.get("/todos/{todo_id}",response_model=TodoSchema)
def get_by_id(todo_id:int,db:Session = Depends(get_db)):
   todo = db.query(Todo).filter(Todo.id==todo_id).first()
   if not todo:
       raise HTTPException(status_code=404,detail="Todo not found")
   return todo

#PUT - Update a TODO by ID
@app.put("/todos/{todo_id}",response_model=TodoSchema)
def update_by_id(todo_id:int,todo:TodoCreate,db:Session = Depends(get_db)):
   db_todo = db.query(Todo).filter(Todo.id==todo_id).first()
   if not db_todo:
       raise HTTPException(status_code=404,detail="Todo not found")
   db_todo.title = todo.title
   db_todo.description = todo.description
   db_todo.completed = todo.completed
   db.commit()
   db.refresh(db_todo)
   return db_todo

#DELETE - Delete a TODO by ID
@app.delete("/todos/{todo_id}",status_code=204)
def delete_by_id(todo_id:int,db:Session = Depends(get_db)):
   db_todo = db.query(Todo).filter(Todo.id==todo_id).first()
   if not db_todo:
       raise HTTPException(status_code=404,detail="Todo not found")
   db.delete(db_todo)
   db.commit()
   return {"message":"Todo deleted successfully"}