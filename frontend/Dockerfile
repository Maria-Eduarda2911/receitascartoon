FROM docker.io/nginxinc/nginx-unprivileged:1.27-alpine
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY app/static/ /usr/share/nginx/html/static/
EXPOSE 8080
