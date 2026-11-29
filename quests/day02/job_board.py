from pydantic import BaseModel, HttpUrl, Field, ValidationError, field_validator, model_validator
class JobPosting(BaseModel):
       title: str
       company: str
       url: HttpUrl
       salary_lpa: float | None = Field(default=None, ge=0)
       remote: bool =Field(default = False)
       location: str | None = Field(default=None)


       @field_validator("title")
       @classmethod
       def validate_title(cls, v: str):
            v=" ".join(v.split())
            if not v:
                raise ValueError("title can't be empty")
            return v

       @model_validator(mode="after")
       def validate_data(self):
            if not self.remote and self.location is None:
                raise ValueError("location is required for on-site jobs")
            return self

def parse_postings(raw: list[dict]) -> tuple[list[JobPosting], list[str]]:
    valid_postings=[]
    errors=[]
    for index, record in enumerate(raw):
        try:
            jobs=JobPosting(**record)
            valid_postings.append(jobs)
        except ValidationError as exc:
            error=exc.errors()[0]
            field=error["loc"][0] if error["loc"] else "posting"
            message=error["msg"]
            errors.append(f"record {index}: {field}: {message}")
    return (valid_postings, errors)
