import random
import time
from collections import OrderedDict

# --- Клас LRUCache ---
class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()

    def get(self, key):
        if key not in self.cache:
            return -1
        # перемістити використаний ключ в кінець
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)


# --- Функції без кешу ---
def range_sum_no_cache(array, left, right):
    return sum(array[left:right + 1])

def update_no_cache(array, index, value):
    array[index] = value


# --- Ініціалізація кешу ---
cache = LRUCache(1000)


# --- Функції з кешем ---
def range_sum_with_cache(array, left, right):
    key = (left, right)
    result = cache.get(key)
    if result == -1:
        result = sum(array[left:right + 1])
        cache.put(key, result)
    return result

def update_with_cache(array, index, value):
    array[index] = value
    # Інвалідація кешу — видалити всі ключі, що включають index
    keys_to_delete = [key for key in cache.cache.keys() if key[0] <= index <= key[1]]
    for key in keys_to_delete:
        del cache.cache[key]


# --- Функція генерації запитів ---
def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n // 2), random.randint(n // 2, n - 1)) for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% запитів — Update
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% — Range
            if random.random() < p_hot:       # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:                             # 5% — випадкові діапазони
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


# --- Основна програма ---
def main():
    n = 100_000
    q = 50_000
    array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)

    # --- Без кешу ---
    arr_copy = array.copy()
    start = time.time()
    for query in queries:
        if query[0] == "Range":
            range_sum_no_cache(arr_copy, query[1], query[2])
        else:
            update_no_cache(arr_copy, query[1], query[2])
    no_cache_time = time.time() - start

    # --- З кешем ---
    arr_copy = array.copy()
    start = time.time()
    for query in queries:
        if query[0] == "Range":
            range_sum_with_cache(arr_copy, query[1], query[2])
        else:
            update_with_cache(arr_copy, query[1], query[2])
    cache_time = time.time() - start

    # --- Результат ---
    speedup = no_cache_time / cache_time if cache_time > 0 else float('inf')
    print(f"Без кешу : {no_cache_time:.2f} c")
    print(f"LRU-кеш  : {cache_time:.2f} c  (прискорення ×{speedup:.2f})")


if __name__ == "__main__":
    main()
