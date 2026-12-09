# Registries and Image Security: Admission check: signed by our CI and from our registry

allowed_registry = "europe-docker.pkg.dev/acme-prod/"
trusted_signer = "https://github.com/acme/data-platform/.github/workflows/release.yml@refs/heads/main"
images = [("europe-docker.pkg.dev/acme-prod/etl@sha256:aa", trusted_signer), ("docker.io/randomuser/etl:latest", None), ("europe-docker.pkg.dev/acme-prod/etl@sha256:bb", "someone-else")]
print([img.split("/")[-1] for img, signer in images if img.startswith(allowed_registry) and "@sha256:" in img and signer == trusted_signer])

# Output: ['etl@sha256:aa']. Unsigned, external or wrongly signed images are rejected before they run.
