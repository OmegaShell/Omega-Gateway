FROM node:24.22.3-bookworm-slim AS cli
RUN npm install --ignore-scripts --prefix /cli opencode-linux-x64@1.19.6
FROM python:3.12.14-slim-bookworm
COPY --from=cli /cli/node_modules/opencode-linux-x64/bin/opencode /usr/local/bin/
WORKDIR /app
COPY Omega-Gateway/ai/*.py Omega-Gateway/ai/admin.html OmegaIota/iota.py OmegaPhi/phi.py ./
COPY rpcnode.ir/ rpcnode.ir/
RUN mkdir /data && chown 10001 /data
USER 10001
ENV BIND=0.0.0.0 CHAT_DB=/data/chat.sqlite PHI_DB=/data/phi.sqlite OMEGA_ENGINE_ROOT=/tmp/engine
CMD ["python","server.py"]
