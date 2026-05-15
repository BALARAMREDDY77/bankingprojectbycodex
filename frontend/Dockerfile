FROM node:22-alpine AS dependencies

WORKDIR /app

COPY package*.json ./
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi

FROM dependencies AS development

COPY . .
EXPOSE 3000
CMD ["npm", "run", "dev", "--", "--port", "3000"]

FROM dependencies AS build

ARG VITE_APP_ENV=production
ARG VITE_API_BASE_URL=/api/v1
ARG VITE_LOG_LEVEL=warn

ENV VITE_APP_ENV=${VITE_APP_ENV} \
    VITE_API_BASE_URL=${VITE_API_BASE_URL} \
    VITE_LOG_LEVEL=${VITE_LOG_LEVEL}

COPY . .
RUN npm run build

FROM nginx:1.27-alpine AS production

ENV NGINX_LISTEN_PORT=8080 \
    NGINX_SERVER_NAME=_

RUN rm -f /etc/nginx/conf.d/default.conf \
    && mkdir -p /usr/share/nginx/html /var/cache/nginx /var/run \
    && chown -R nginx:nginx /usr/share/nginx/html /var/cache/nginx /var/run /etc/nginx/conf.d

COPY --from=build --chown=nginx:nginx /app/dist /usr/share/nginx/html
COPY --chown=nginx:nginx nginx.conf /etc/nginx/templates/default.conf.template

USER nginx
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD wget --spider -q "http://127.0.0.1:${NGINX_LISTEN_PORT}/health" || exit 1

CMD ["nginx", "-g", "daemon off;"]
