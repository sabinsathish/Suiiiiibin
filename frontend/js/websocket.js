const WS_URL = 'ws://localhost:8000/ws';

class HealthSevaWS {
  constructor(onMessage) {
    this.onMessage = onMessage;
    this.ws = null;
    this.reconnectDelay = 3000;
  }

  connect() {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) return;

    this.ws = new WebSocket(WS_URL);

    this.ws.onopen = () => {
      console.log('WebSocket connected');
      this.pingInterval = setInterval(() => {
        if (this.ws.readyState === WebSocket.OPEN) this.ws.send('ping');
      }, 30000);
    };

    this.ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        if (msg.type !== 'pong' && this.onMessage) this.onMessage(msg);
      } catch (e) {
        console.error('WS parse error', e);
      }
    };

    this.ws.onclose = () => {
      clearInterval(this.pingInterval);
      setTimeout(() => this.connect(), this.reconnectDelay);
    };

    this.ws.onerror = () => this.ws.close();
  }

  disconnect() {
    clearInterval(this.pingInterval);
    if (this.ws) this.ws.close();
  }
}
