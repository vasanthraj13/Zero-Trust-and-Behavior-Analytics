FROM node:20-alpine
WORKDIR /src
COPY package.json package-lock.json* ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 5173
CMD ["npm", "run", "preview"]
FROM node:20-alpine
WORKDIR /src
COPY package.json package-lock.json* ./
RUN npm ci --silent
COPY . .
CMD ["npm", "run", "dev"]
