FROM node:20

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

# build vue project
RUN npm run build

# install static server
RUN npm install -g serve

EXPOSE 5173

# production server
CMD ["serve", "-s", "dist", "-l", "5173"]