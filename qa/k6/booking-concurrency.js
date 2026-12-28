import http from 'k6/http';
import { check, sleep } from 'k6';
import { Counter, Rate } from 'k6/metrics';

// 运行前：
// 1. 执行 qa/sql/load_test_users.sql 构造 500 个独立患者；
// 2. 将目标号源扩容：UPDATE slot_quota SET quota_total=200,remain=200 WHERE id=${SLOT_ID};
// 3. SLOT_ID=600xxx BASE_URL=http://localhost:8081 k6 run --vus 200 --iterations 200 booking-concurrency.js

const BASE = __ENV.BASE_URL || 'http://localhost:8081';
const SLOT_ID = __ENV.SLOT_ID;
const success = new Counter('booking_success');
const soldOut = new Counter('booking_sold_out');
const conflict = new Counter('booking_conflict');
const errorRate = new Rate('booking_error_rate');

export const options = {
  scenarios: {
    rush_200: { executor: 'per-vu-iterations', vus: 200, iterations: 1, maxDuration: '60s' }
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<500']
  }
};

function login(index) {
  const username = `loaduser${String(index).padStart(4, '0')}`;
  const res = http.post(`${BASE}/api/auth/login`,
    JSON.stringify({ username, password: '123456' }),
    { headers: { 'Content-Type': 'application/json' } });
  return res.json('data.token');
}

export function setup() {
  const tokens = [];
  for (let i = 1; i <= 200; i++) tokens.push(login(i));
  return { tokens };
}

export default function (data) {
  if (!SLOT_ID) throw new Error('必须设置 SLOT_ID');
  const token = data.tokens[__VU - 1];
  const payload = JSON.stringify({ slotId: Number(SLOT_ID), condition: '并发压测' });
  const res = http.post(`${BASE}/api/appointments`, payload, {
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
      'Idempotency-Key': `load-${__VU}-${__ITER}`
    }
  });
  const body = res.json();
  const ok = check(res, {
    'HTTP 200': r => r.status === 200,
    '业务返回可识别': r => body && typeof body.code === 'number'
  });
  errorRate.add(!ok);
  if (body?.code === 0) success.add(1);
  else if ([30001, 30002].includes(body?.code)) soldOut.add(1);
  else if ([40901, 40904].includes(body?.code)) conflict.add(1);
  else errorRate.add(1);
  sleep(0.1);
}

export function handleSummary(data) {
  return {
    'qa/reports/k6-booking-summary.json': JSON.stringify(data, null, 2)
  };
}
