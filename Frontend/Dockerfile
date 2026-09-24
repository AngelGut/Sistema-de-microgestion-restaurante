FROM node:20-alpine AS build

WORKDIR /app
COPY package*.json ./
# The dependency tree includes packages with peer ranges that are stricter than
# the React version used by this app. Keep the lockfile as the source of truth,
# but let npm resolve those peer declarations in Railway's Linux builder.
RUN npm ci --legacy-peer-deps --no-audit --no-fund

COPY . .
ARG REACT_APP_API_URL=/api
ARG REACT_APP_WS_URL=/ws
ENV REACT_APP_API_URL=$REACT_APP_API_URL
ENV REACT_APP_WS_URL=$REACT_APP_WS_URL
# CRA treats warnings as build failures when CI=true, which is commonly set by
# hosted builders. Warnings should not prevent this production image from being built.
ENV CI=false
RUN npm run build

FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/build /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
