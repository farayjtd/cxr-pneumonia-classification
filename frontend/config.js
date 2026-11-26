/* Local demo: use the same origin, e.g. http://127.0.0.1:8000/demo/ .
   If deploying frontend to Vercel, change API_BASE to your public HTTPS
   backend URL (which must support PyTorch CUDA S4 + Grad-CAM).
   Example: window.CXR_CONFIG = { API_BASE: 'https://api.example.com' };
*/

window.CXR_CONFIG = {
  API_BASE: "https://walks-expansys-pct-edition.trycloudflare.com"
};