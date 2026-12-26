# ADR 0003 · Keep original documents in private Amazon S3 storage

**Accepted for the pilot**

Reviewers need to compare proposed guidance with the source, including diagrams whose arrows can disappear during text extraction. Store original PDFs and reviewed figures privately in Amazon S3. The planned PostgreSQL records associate a protocol revision with the relevant object, source revision, page and region where needed.

## Alternatives and consequences

Storing the binary content in the relational database would simplify transactional updates while tying document growth and backups to clinical records. Keeping only extracted text would lose visual evidence. Object storage keeps original and derived material independently retrievable at the cost of coordinating two stores.

Authorize file retrieval for the patient and revision. A stored object reference alone grants no access. Account for uploads that succeed when saving their database references fails. Changing an extraction method must leave the original available for comparison.

[Upload, review and figure handling](../architecture/02-container-diagram.md#how-an-illustration-reaches-the-phone)
