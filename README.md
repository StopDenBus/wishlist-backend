# wishlist-backend

## Development

```sh
uv sync
uv run pytest
```

## Releases

Releases are created by [semantic-release](https://semantic-release.gitbook.io) from
[Conventional Commits](https://www.conventionalcommits.org) on `main`:

- `fix:` creates a patch release
- `feat:` creates a minor release
- `feat!:` or a `BREAKING CHANGE:` footer creates a major release
- `chore:`, `ci:`, `docs:` and `test:` do not create a release

Every release publishes a GitHub release and the image
`ghcr.io/stopdenbus/wishlist-backend/wishlist-backend:v<version>`.
Run the `Release` workflow manually with `dry_run` to see the next version without publishing.
