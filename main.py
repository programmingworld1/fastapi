from typing import Annotated, Any, Literal
from fastapi.responses import JSONResponse
from pydantic import AfterValidator

from fastapi import Cookie, FastAPI, File, Form, HTTPException, Header, Query, Path, Body, Request, UploadFile
from pydantic import BaseModel, Field

app = FastAPI()


def check_valid_id(id: str):
    if int(id) > 10:
        raise ValueError('Invalid ID, number too high')
    return id

# query parameter
# path parameter
# input validation (Path for path, Query for =Parameter queries)
# metadata, info about endpoint (openAPI / Swagger)
# AfterValidator: additional validation after the other
@app.get("/items/{itemid}",
    response_description="The created item",
    tags=["items"])
async def read_items(
        itemid: Annotated[
            int, 
            Path(title="The ID of the item to get")], 
        p: str, 
        q: Annotated[
            str | None, 
            Query(
                title="queryparam", 
                description="Query string for the items to search in the database that have a good match",
                max_length=5,
                deprecated=True
                ),
            AfterValidator(check_valid_id),
        ] = None
    ):
    """
    Create an item with all the information:

    - **name**: each item must have a name
    - **description**: a long description
    - **price**: required
    - **tax**: if the item doesn't have tax, you can omit this
    - **tags**: a set of unique tag strings for this item
    """
    result = str(itemid) + p + q

    return result


class QueryParamsInObject(BaseModel):
    limit: int = Field(100, gt=0, le=100, examples=["A very nice item"])
    offset: int = Field(0, ge=0)
    order_by: Literal["created_at", "updated_at"] = "created_at"
    tags: list[str] = []


# Multiple query parameters grouped in object
@app.post("/Human/")
async def create_human(human: Annotated[QueryParamsInObject, Query()]):
    return human

class Apple(BaseModel):
    url: str
    name: str

class Image(BaseModel):
    url: str
    name: str

class Human(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None
    image: Image | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Foo",
                    "description": "A very nice Item",
                    "price": 35.4,
                    "tax": 3.2,
                }
            ]
        }
    }

class User(BaseModel):
    username: str
    full_name: str | None = None

# multiple objects
# just like query, path there is also one for body
@app.put("/items/{item_id}", response_model=Human, tags=["items"])
async def update_item(
    item_id: int, 
    human: Annotated[Human, Body(embed=True)], 
    user: Annotated[User, Body(embed=True)], 
    importance: Annotated[Human, Body(embed=True)]):
    results = {"item_id": item_id, "human": human, "user": user, "importance": importance}
    return results

@app.put("/apples/")
async def read_apples(ads_id: Annotated[str | None, Cookie()] = None):
    return {"ads_id": ads_id}

@app.get("/headers/")
async def read_headers(user_agent: Annotated[str | None, Header()] = None):
    return {"User-Agent": user_agent}

class UserIn(BaseModel):
    username: str
    password: str
    email: str
    full_name: str | None = None


class UserOut(BaseModel):
    username: str
    email: str
    full_name: str | None = None

# response_model, when returning something it will filter out everything not defined in the response_model, in this case the password
@app.post("/user/", response_model=UserOut, deprecated=True)
async def create_user(user: UserIn) -> Any:
    return user


@app.post("/files/", tags=["items"])
async def create_file(file: Annotated[bytes, File(description="A file read as bytes")]):
    return {"file_size": len(file)}


@app.post("/uploadfile/", tags=["items"])
async def create_upload_file(
    file: Annotated[UploadFile, File(description="A file read as UploadFile")],
):
    return {"filename": file.filename}


items = {"foo": "The Foo Wrestlers"}


@app.get("/exceptionhandling/{item_id}")
async def read_item(item_id: str):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"item": items[item_id]}


class UnicornException(Exception):
    def __init__(self, name: str):
        self.name = name



@app.exception_handler(UnicornException)
async def unicorn_exception_handler(request: Request, exc: UnicornException):
    return JSONResponse(
        status_code=418,
        content={"message": f"Oops! {exc.name} did something. There goes a rainbow..."},
    )

@app.get("/unicorns/{name}")
async def read_unicorn(name: str):
    if name == "yolo":
        raise UnicornException(name=name)
    return {"unicorn_name": name}

