# Run ARC DEV with your preferred container manager

This development beta connects to services you already run. Arcane is the default manager, but is not required. All installation recipes here build the same development source and use port 8006.

- **Arcane:** synchronize the complete repository, choose branch `dev` and `compose.yaml`, then enter your own values from `.env.example` in its Environment editor.
- **Docker Compose:** copy `.env.example` to `.env`, set `ARC_ADMIN_PASSWORD` and the host bind address, then run `docker compose up -d --build`.
- **Portainer:** use the complete repository as the build context and select `compose.portainer.yaml`. Enter the same environment values.
- **Dockge:** clone the source into the stack directory and use `compose.yaml`, `.env` and the local build context.

Start with provider writes disabled. Complete first-run setup, test connections, and review previews before enabling writes. Administrator confirmation remains required by default. Use a separate state volume for each independent installation; retain the existing volume when updating.
