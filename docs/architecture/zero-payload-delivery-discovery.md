# Zero-payload delivery discovery

Track 12A inspected delivery for the pinned q4 graph and its external-data file with HEAD requests. Redirect following started disabled. Each hop stayed on HTTPS. Response bodies were not saved. Temporary query parameters were removed before any record was written.

The initial host is `huggingface.co`. The observed delivery host is `us.aws.cdn.hf.co`, class `huggingface-delivery`. One redirect was observed. Content lengths matched the published sizes, 300023 and 2842501120 bytes. Range support was `bytes`. The linked etag matched the Git LFS SHA-256. The delivery etag is a reconstruction id and is not that SHA-256.

`cas-server.xethub.hf.co` appeared in a link header and was not contacted. A later transfer must stop if the host, the scheme, the content length, or the revision identity differs from this preflight. Signed URLs are not part of the record.

Payload bytes saved for the graph, the external data, and `tokenizer.json` stay 0. The metadata ledger for this review is 119899 bytes, under the 8388608 byte ceiling.
