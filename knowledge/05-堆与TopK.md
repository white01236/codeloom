# 05 · 堆与 TopK【数据结构】

## 考点清单

- [ ] 堆的完全二叉树表示与上浮/下沉
- [ ] Python heapq(小顶堆)与 C++ priority_queue(默认大顶堆)
- [ ] Top-K 口诀:最大 K 个用小顶堆
- [ ] 第 K 大元素(重复值分别计数)
- [ ] 建堆 O(n) vs 逐个插入 O(n log n)
- [ ] 手写快排分区求 Top-K(quickselect)

## 一、考点要点

1. **堆序性质**:父 ≤ 子(小顶堆)或父 ≥ 子(大顶堆);根即最值;不是全序。
2. **Top-K 口诀**:最大 K 个 → 容量 K 的**小**顶堆,新值 > 堆顶才替换;反之用大顶堆。
3. **第 K 大** = 最大 K 个里最小的 = 小顶堆堆顶(重复值分别计数)。
4. **quickselect**:快排分区后只递归一侧,平均 O(n)。

## 二、Python 示例

### heapq:Top-K 与第 K 大(平台题 heap_topk / kth_largest)
```python
import heapq

def top_k_largest(vals, k):
    heap = []                          # 小顶堆,容量 k
    for v in vals:
        if len(heap) < k:
            heapq.heappush(heap, v)
        elif v > heap[0]:
            heapq.heapreplace(heap, v)  # 弹堆顶入新值
    return sorted(heap)                # 升序输出前 k 大

print(top_k_largest([3, 1, 5, 2, 4], 2))  # [4, 5]

def kth_largest(vals, k):
    heap = vals[:k]
    heapq.heapify(heap)                # O(k) 建堆
    for v in vals[k:]:
        if v > heap[0]:
            heapq.heapreplace(heap, v)
    return heap[0]

print(kth_largest([3, 1, 5, 2, 4], 2))    # 4
print(kth_largest([7, 7, 2], 2))          # 7(重复值分别计数)
```

### 手写小顶堆(理解下沉/上浮)
```python
def sift_down(a, i, n):
    while 2 * i + 1 < n:
        child = 2 * i + 1
        if child + 1 < n and a[child + 1] < a[child]:
            child += 1
        if a[i] <= a[child]:
            break
        a[i], a[child] = a[child], a[i]
        i = child

a = [5, 2, 9, 1, 5, 6]
n = len(a)
for i in range(n // 2 - 1, -1, -1):   # 自底向上建堆 O(n)
    sift_down(a, i, n)
# a[0] 恒为最小;pop = 把 a[0] 与 a[n-1] 交换后 n-=1 再下沉
```

## 三、C++ 示例

```cpp
#include <iostream>
#include <vector>
#include <queue>
using namespace std;

// Top-K:容量 k 的小顶堆(默认 priority_queue 是大顶堆,取 greater)
vector<int> topKLargest(vector<int>& vals, int k) {
    priority_queue<int, vector<int>, greater<int>> heap;   // 小顶堆
    for (int v : vals) {
        if ((int)heap.size() < k) heap.push(v);
        else if (v > heap.top()) { heap.pop(); heap.push(v); }
    }
    vector<int> out;
    while (!heap.empty()) { out.push_back(heap.top()); heap.pop(); }
    // out 此时升序(弹出的都是当前最小)
    return out;
}

// 第 K 大
int kthLargest(vector<int>& vals, int k) {
    priority_queue<int, vector<int>, greater<int>> heap;
    for (int v : vals) {
        if ((int)heap.size() < k) heap.push(v);
        else if (v > heap.top()) { heap.pop(); heap.push(v); }
    }
    return heap.top();
}

// quickselect:平均 O(n) 求第 k 大
int quickSelect(vector<int>& a, int lo, int hi, int k) {   // k 为 0 起下标(降序第 k)
    int pivot = a[(lo + hi) / 2];
    int i = lo, j = hi;
    while (i <= j) {
        while (a[i] > pivot) i++;      // 降序分区
        while (a[j] < pivot) j--;
        if (i <= j) { swap(a[i], a[j]); i++; j--; }
    }
    if (k <= j) return quickSelect(a, lo, j, k);
    if (k >= i) return quickSelect(a, i, hi, k);
    return a[k];
}

int main() {
    vector<int> a = {3, 1, 5, 2, 4};
    vector<int> t = topKLargest(a, 2);
    cout << t[0] << " " << t[1] << "\n";   // 4 5(升序)
    cout << kthLargest(a, 2) << "\n";      // 4
    return 0;
}
```

## 四、高频追问速答

1. **为什么最大 K 个用小顶堆?** 堆顶是前 K 大中"最弱"的门槛,新值超过门槛才配进来;容量恒为 K → O(n log k),k≪n 时远优于全排序。
2. **建堆为什么是 O(n)?** 自底向上,大部分节点下沉高度小;求和 Σh·(n/2^h) 收敛于 O(n)。
3. **堆 vs 快速选择?** 堆 O(n log k)、可处理数据流;quickselect 平均 O(n) 但最坏 O(n²)、需修改数组。

## 易错点

1. Python heapq 只有**小顶堆**;要大顶堆 push 负值。
2. `heapreplace` = 弹出+推入一步;`heappushpop` 是先比较再动,选错顺序结果不同。
3. C++ `priority_queue` 默认**大顶堆**;写 Top-K 小顶堆时模板三参数一个都不能少。
4. 第 K 大若题目要求"第 K 个不同值",需先去重——审题。
