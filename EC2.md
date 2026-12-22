# EC2 deployment guide

Use a fresh checkout at `~/early` on a Linux host with Docker Engine and Compose. Keep the EC2 configuration separate from any existing deployment. Run from the repository root.

```sh
cp -n compose.ec2.yaml compose.yaml
docker compose -f compose.yaml config -q
COMPOSE_PARALLEL_LIMIT=1 docker compose -f compose.yaml build
docker compose -f compose.yaml up -d
curl -fsS http://127.0.0.1:8502/_stcore/health
```

Streamlit serves the dashboard on loopback port 8502. The refresh service checks every five minutes for a new calendar day in America/New_York, even when the dashboard is closed. Existing deployments using a copied compose.yaml need to merge the refresh service from compose.ec2.yaml and rebuild the image. Cached data persists in ./data. The README and reports are read-only retrieval sources. Review documents before adding them to the knowledge base.

The base configuration binds to loopback and needs no paid API key. Use an SSH tunnel for private access. Before enabling public access, configure a gateway, TLS and access controls. Use only public or synthetic inputs. Keep credentials, generated overrides and dataset caches out of Git and images.

The [shared gateway and optional RAG controls](https://github.com/RahulJung/HL7-Intelligence-Pipeline/blob/v1.1.0/EC2.md) support both companion apps on one host. They require both checkouts. After enabling overrides, run `docker compose` without `-f` to load both compose.yaml and compose.override.yaml. Requests are limited across visitors. A provider account may still incur charges.
