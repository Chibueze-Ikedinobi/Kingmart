FROM python:3.12-slim
WORKDIR /app
RUN mkdir data && chown 10001:10001 data
COPY app.py .
ENV HOST=0.0.0.0
USER 10001:10001
EXPOSE 8080
CMD ["python","-u","app.py"]
