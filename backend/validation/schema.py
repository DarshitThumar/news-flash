REQUIRED_FIELDS = [

    "article_id",
    "title",
    "url"

]


OPTIONAL_FIELDS = [

    "description",
    "content",
    "image_url",
    "published_at",
    "source",
    "source_url",
    "keyword",
    "collected_at",
    "language",
    "country"

]


EXPECTED_FIELDS = REQUIRED_FIELDS + OPTIONAL_FIELDS


FIELD_TYPES = {

    "article_id": str,

    "title": str,

    "description": str,

    "content": str,

    "url": str,

    "image_url": (str, type(None)),

    "published_at": (str, type(None)),

    "source": str,

    "source_url": (str, type(None)),

    "keyword": str,

    "collected_at": str,

    "language": str,

    "country": str

}