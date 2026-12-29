# Attachment uploads

`POST /api/v1/attachments/` accepts a multipart `file` field. The backend stores
the object in the configured S3 bucket under `attachments/{attachment_id}` and
persists the original filename as the attachment title and the object key in
PostgreSQL.

`GET /api/v1/attachments/` lists attachments, newest first (`page`, `size`).
`GET /api/v1/attachments/{attachment_id}/download` streams the stored file.
`DELETE /api/v1/attachments/{attachment_id}` removes the stored file and its row.

Configure `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `S3_BUCKET_NAME`, and
`S3_REGION` in the backend environment. The backend requires all four settings
at startup.