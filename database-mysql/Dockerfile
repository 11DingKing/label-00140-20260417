FROM mysql:8.0

ENV MYSQL_ROOT_PASSWORD=yolov13_db_pass
ENV MYSQL_DATABASE=yolov13_detect
ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8

COPY init.sql /docker-entrypoint-initdb.d/

EXPOSE 3306
