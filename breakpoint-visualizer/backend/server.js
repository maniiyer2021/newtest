const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');
const http = require('http');
const { Server } = require('socket.io');

const app = express();
app.use(cors());
app.use(bodyParser.json());

const server = http.createServer(app);
const io = new Server(server, {
  cors: {
    origin: "http://localhost:3000",
    methods: ["GET", "POST"]
  }
});

let requests = [];

app.post('/api/request', (req, res) => {
  const request = req.body;
  requests.unshift(request); // Add new request to the beginning
  io.emit('newRequest', request); // Emit the new request to all connected clients
  res.status(201).send(request);
});

app.get('/api/requests', (req, res) => {
  const { page = 1, limit = 10 } = req.query;
  const startIndex = (page - 1) * limit;
  const endIndex = page * limit;
  const paginatedRequests = requests.slice(startIndex, endIndex);

  res.json({
    page,
    limit,
    total: requests.length,
    requests: paginatedRequests,
  });
});

const PORT = process.env.PORT || 5000;
server.listen(PORT, () => console.log(`Server running on port ${PORT}`));
