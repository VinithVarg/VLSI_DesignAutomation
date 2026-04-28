$ErrorActionPreference = "Stop"

docker build -f Dockerfile-base -t example-agent-base .
docker build -f Dockerfile-agent -t example-agent --no-cache .
