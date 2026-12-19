FROM node:18-alpine AS build
WORKDIR /app
COPY . .
RUN mkdir -p /app/build && echo "<h1>Kittygram</h1>" > /app/build/index.html

FROM alpine:3.19
RUN mkdir -p /static
COPY --from=build /app/build/ /static/
CMD ["sh", "-c", "cp -r /static/* /static_volume/ 2>/dev/null || true; sleep infinity"]
