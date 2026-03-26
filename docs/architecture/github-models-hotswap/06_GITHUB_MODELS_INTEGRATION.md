# GitHub Models Integration Design

## What GitHub Models currently provides

GitHub Models provides:
- a catalog API for listing models
- an inference API for chat completions
- prompt files stored in repository as `.prompt.yml`
- comparison and evaluation tooling
- `gh models eval` command-line support
- organization controls for model restrictions
- billing and budget support
- BYOK support in public preview for some custom model cases

## Recommended NovelWriter integration layers

### A. Catalog sync adapter
Pull from the GitHub Models catalog endpoint and normalize fields.

### B. Inference adapter
Send stage-bound inference requests using the provider model ID resolved by the router.

### C. Prompt repository adapter
Link NovelWriter stage prompt bindings to repo-stored `.prompt.yml` prompt configurations.

### D. Evaluation adapter
Use GitHub Models evaluations where useful, but keep NovelWriter’s own evaluation trace model.

## External data model from GitHub catalog

GitHub’s catalog API returns fields such as:
- `id`
- `name`
- `publisher`
- `registry`
- `summary`
- `html_url`
- `version`
- `capabilities`
- `limits`
- `rate_limit_tier`
- `supported_input_modalities`
- `supported_output_modalities`
- `tags`

NovelWriter should preserve the raw record in `CatalogModel`.

## Catalog sync schedule

### Minimum
- on server startup
- manual refresh from admin UI
- scheduled refresh every 6 to 24 hours

### Better
- shorter refresh in development
- daily refresh in production
- cache invalidation when routing sees unknown model IDs

## CatalogModel schema

```json
{
  "snapshot_id": "string",
  "provider": "github_models",
  "provider_model_id": "string",
  "name": "string",
  "publisher": "string",
  "registry": "string | null",
  "summary": "string | null",
  "html_url": "string | null",
  "version": "string | null",
  "capabilities": ["string"],
  "limits": {
    "max_input_tokens": 0,
    "max_output_tokens": 0
  },
  "rate_limit_tier": "string | null",
  "supported_input_modalities": ["text"],
  "supported_output_modalities": ["text"],
  "tags": ["string"],
  "fetched_at": "datetime",
  "raw_payload": {}
}
```

## Inference request mapping

NovelWriter internal request:
- stage id
- selected model profile
- prompt binding
- artifact inputs
- variables
- sampling params
- trace ids
- review policy
- stream flag

GitHub inference request:
- model
- messages
- temperature and similar params
- stream flag
- auth
- optional org attribution

## Prompt strategy

GitHub prompt files should be treated as:
- versioned prompt configs
- stage templates
- evaluation-capable assets
- editable repo artifacts

NovelWriter should not depend on GitHub prompt files alone to express all routing or artifact policy.
That policy belongs in NovelWriter’s own schema layer.

## Error normalization

Normalize GitHub-specific failures into NovelWriter internal error types:
- `CatalogUnavailable`
- `ModelNotAllowed`
- `ModelNotFound`
- `QuotaLimited`
- `RateLimited`
- `ContextTooLarge`
- `StreamingUnsupported`
- `PreviewModelBlocked`
- `ProviderUnavailable`
- `EvaluationUnavailable`

## Production posture

Even if GitHub Models is the chosen provider path, the provider boundary must remain abstract because:
- GitHub Models documentation still notes preview status and changeability for key features
- some limits and model availability may shift
- organizations may restrict the available set
- future BYOK or direct-provider routing may be desirable

## Recommended implementation classes

```python
class GitHubModelsCatalogClient: ...
class GitHubModelsInferenceClient: ...
class GitHubModelsProvider: ...
class GitHubModelsCatalogSyncJob: ...
class GitHubPromptBindingResolver: ...
class GitHubModelsEvalRunner: ...
```
