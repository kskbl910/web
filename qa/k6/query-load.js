import http from 'k6/http';
import { check } from 'k6';

const BASE = __ENV.BASE_URL || 'http://localhost:8081';
const TOKEN = __ENV.PATIENT_TOKEN;

export const options = {
  stages: [
    { duration: '30s', target: 50 },
    { duration: '1m', target: 100 },
    { duration: '30s', target: 200 },
    { duration: '20s', target: 0 }
  ],
  thresholds: { http_req_duration: ['p(95)<200'], http_req_failed: ['rate<0.01'] }
};

export default function () {
  const headers = { Authorization: `Bearer ${TOKEN}` };
  const responses = http.batch([
    ['GET', `${BASE}/api/departments`, null, { headers }],
    ['GET', `${BASE}/api/schedules`, null, { headers }],
    ['GET', `${BASE}/api/appointments/mine`, null, { headers }]
  ]);
  responses.forEach(r => check(r, { 'status 200': x => x.status === 200 }));
}
