import csv
import io

FIELD = ["product", "quantity", "price"]

def str2num(input_str):
    value = input_str.strip()
    # 잘못된 값("abc", "ㅗ")
    if not value.isascii() or not value.isdecimal():
        # 한글 메시지가 담긴 ValueError
        raise ValueError('양의 정수를 입력하세요.')
    value = int(value)
    # 잘못된 값(범위 이탈)
    if not 1 <= value <= 1_000_000:
        # 한글 메시지가 담긴 ValueError
        raise ValueError('입력값은 1~1000000 범위 입니다.')
    # 반환
    return value

def quote(price, quantity, shipping = 3000):
    subtotal = price * quantity
    return subtotal + shipping

def sum_values(*args):
    return sum(args)

def parse_sales(raw):
    # 파일 크기 제한
    if len(raw) > 100_000:
        raise ValueError('파일은 100KB 이하로 준비하세요.')
    try:
        # utf-8-sig 
        text = raw.decode('utf-8-sig')
        reader = csv.DictReader(io.StringIO(text), strict=True)

        # 필수열 ['product', 'quantity', 'price'] 검증
        if reader.fieldnames != FIELD:
            raise ValueError('필수 열 순서: product, quantity, price')
        
        rows=[]
        # 행별 범위 검사
        for number, source in enumerate(reader, 2):
            # print(source)
            if len(rows)>=1000:
                raise ValueError('데이터는 1000행 이하로 준비하세요.')
            if set(source)!= set(FIELD) or None in source.values():
                raise ValueError(f'{number}번째 레코드의 열을 확인하세요.')
            product = source['product'].strip()
            if not product or len(product) > 40:
                raise ValueError('상품명은 1~40글자 입니다.')
            numeric = []
            for name in ('quantity', 'price'):
                value = source[name].strip()
                if not value.isascii() or not value.isdecimal():
                    raise ValueError(f'{name}에는 양의 정수를 입력하세요.')
                value = int(value)
                if not 1 <= value <= 1_000_000:
                    raise ValueError(f'{name}은 1~1000000 범위 입니다.')
                numeric.append(value)
            rows.append(dict(product=product, quantity=numeric[0], price=numeric[1]))
        return rows
    except UnicodeDecodeError as exc:
        raise ValueError('UTF-8 CSV를 사용하세요.') from exc
    except csv.Error as exc:
        raise ValueError('CSV 형식을 확인하세요.') from exc

def summarize(rows):
    by_product= {}
    for row in rows:
        name = row['product']
        by_product[name] = by_product.get(name, 0) + row['quantity'] * row['price']
    return {'revenue': sum(by_product.values()),
            'quantity': sum(row['quantity'] for row in rows),
            'by_product': by_product}
