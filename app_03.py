import json

# 초기 상품 카탈로그
items = [("book", 12000),
         ("note", 8000),
         ("pen", 1500),
         ("bag", 25000),
         ("cup", 6000)]
print("기존 상품 카탈로그")
print(f"상품명\t 가격")
for item in items:
    print(f"{item[0]}\t {item[1]}")

# 상품 목록을 sorted로 정렬
# item[1] = 금액
items = sorted(items, key= lambda item: item[1], reverse=True)
print("\n정렬한 상품 카탈로그")
print(f"상품명\t 가격")
for item in items:
    print(f"{item[0]}\t {item[1]}")
# 최고가
print(f"\n최고가 상품: {items[0][0]}")
# 최저가
print(f"최저가 상품: {items[-1][0]}")
# 추천 TOP3 
best = list()
for item in items[:3]:
    best.append(item[0])
print(f"추천 TOP 3: {", ".join(best)}")

owned_items = {"book", "pen"} # set type
wish_items = {"pen", "bag"} # set type

# 1. 
aitems = sorted(owned_items & wish_items) # 교집합
bitems = sorted(wish_items - owned_items) # 차집합
citems = sorted(owned_items | wish_items) # 합집합
print("보유 상품 목록 ", ", ".join(owned_items))
print("관심 상품 목록 ", ", ".join(wish_items))
print("교집합: ", ", ".join(aitems))
print("차집합: ", ", ".join(bitems))
print("교집합: ", ", ".join(citems))

# 2. 
dict_sample = {}
set_sample = set()
print("\n{}로 생성 시 타입이 딕셔너리임. 빈집합은 set()으로 생성해야함")
print("{}의 타입: ", type(dict_sample).__name__)
print("set()의 타입: ", type(set_sample).__name__)

# 3. 
items_nums = [2, 3, 0, -1, 1]
price = 10000
prices = [10000, 20000]
# 0 이하를 제외하는 금액 리스트

print("\n기존 수량 목록", items_nums)
prices_nums = [items_num * 10000 for items_num in items_nums if not items_num<=0]
print("0 이하를 제외한 금액(수량 * 금액) 리스트: ", prices_nums)
report = {str(i + 1): value for i, value in enumerate(prices_nums)}
print("정산 리포트: ", report)

json_report = json.dumps(report, ensure_ascii=False)
print("직렬화(텍스트)")
print(json_report)
report = json.loads(json_report)
print("복원(텍스트)")
print(report)