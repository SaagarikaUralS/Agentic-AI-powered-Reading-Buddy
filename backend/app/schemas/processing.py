from pydantic import BaseModel


class ProcessingResponse(BaseModel):

    document_id: int

    chapters_extracted: int

    passages_extracted: int

    status: str