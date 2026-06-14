FROM node:20-slim

WORKDIR /app

COPY frontend/package.json /app/frontend/package.json
WORKDIR /app/frontend
RUN npm install

COPY frontend /app/frontend

EXPOSE 5173

CMD ["npm", "run", "dev"]
