-- 号源原子预扣：KEYS[1]=hospital:slot:stock:{slotId}
-- 返回：剩余数(>=0)；-1=售罄；-2=缓存键不存在，需要回源重建
local stock = redis.call('GET', KEYS[1])
if stock == false then
  return -2
end
local n = tonumber(stock)
if n <= 0 then
  return -1
end
return redis.call('DECR', KEYS[1])
