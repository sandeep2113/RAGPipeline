# RAGPipeline
RAGPipeline

## Run with Docker Compose

Set `GROQ_API_KEY` in your PowerShell environment, then run:

```powershell
docker compose up --build -d
```

The API is bound to localhost at <http://127.0.0.1:8003>. Check its health at
`/health` and open the interactive API docs at `/docs`. The local `data/`
directory is mounted into the container and is not copied into the image.

Stop the service with `docker compose down`.

The container installs only API dependencies. To install notebook and
sentence-transformers dependencies into the local environment, run
`uv sync --extra notebook --extra embeddings`.

## Run on local Kubernetes

The Kubernetes template uses `ragpipeline:local` with `imagePullPolicy: Never`.
The image must already exist in the Kubernetes node's containerd image store.
Docker Compose's local image store is separate from the Docker Desktop
Kubernetes cluster; for that cluster, publish the image to a private registry,
update `image` and `imagePullPolicy` in `k8s/app.yaml`, and configure an
`imagePullSecret` before applying the deployment. Do not publish the image
publicly.

After making the image available to the cluster, create storage and the
namespace:

```powershell
kubectl apply -f k8s/storage.yaml
kubectl apply -f k8s/data-seed.yaml
kubectl wait --for=condition=Ready pod/ragpipeline-data-seed -n ragpipeline --timeout=180s
```

Copy the local RAG corpus into the persistent volume once:

```powershell
$archive = Join-Path $env:TEMP "ragpipeline-data.tar.gz"
tar -czf $archive -C data .
kubectl cp -n ragpipeline $archive ragpipeline-data-seed:/tmp/ragpipeline-data.tar.gz
kubectl exec -n ragpipeline ragpipeline-data-seed -- tar -xzf /tmp/ragpipeline-data.tar.gz -C /data
Remove-Item -LiteralPath $archive
kubectl delete -f k8s/data-seed.yaml
```

Create a Kubernetes Secret from the current PowerShell environment (the key is
not stored in the repository):

```powershell
kubectl create secret generic ragpipeline-groq -n ragpipeline --from-literal="GROQ_API_KEY=$env:GROQ_API_KEY"
kubectl apply -f k8s/app.yaml
kubectl rollout status deployment/ragpipeline -n ragpipeline
kubectl port-forward -n ragpipeline service/ragpipeline 8004:8000
```

The Kubernetes service is internal-only. With port-forward running, use
<http://127.0.0.1:8004/docs>. Do not commit credentials or local corpus files.
