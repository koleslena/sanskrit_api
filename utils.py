import math

def clean_data(data: str) -> str:
    if not data:
        return ""
        
    sb = []
    # Разбиваем строку по точке с запятой (разделение групп)
    heads = data.split(";")
    
    for head in heads:
        if not head:
            continue
            
        split = head.split(",")
        if len(split) < 3:
            continue
            
        try:
            # В используются индексы 1 и 2, так как индекс 0 — это имя словаря/таблицы
            start = float(split[1])
            end = float(split[2])
        except ValueError:
            print(f"Error parsing data in segment: {head}")
            continue

        # Проверяем, есть ли точка в исходной строке сегмента
        if "." in head:
            float_item = start
            # Добавляем крошечную дельту (0.01), чтобы избежать проблем с точностью float в условии <=
            while float_item <= (end + 0.01):
                rounded_int = round(float_item)
                
                # Аналог Go: if floatItem != math.Round(floatItem)
                if not math.isclose(float_item, rounded_int, abs_tol=1e-9):
                    sb.append(f"{float_item:.2f}")  # Дробные округляем до 2 знаков (например, 1.10)
                else:
                    sb.append(f"{float_item:.1f}")  # Целые округляем до 1 знака (например, 1.0)
                
                # Шаг +0.1 с округлением до 1 знака после запятой
                # Аналог Go: math.Round((floatItem+0.1)*10) / 10
                float_item = round((float_item + 0.1) * 10) / 10
        else:
            # Если точки нет, это обычный целочисленный шаг
            float_item = start
            while float_item <= (end + 0.01):
                sb.append(f"{float_item:.0f}")
                float_item += 1.0

    return ",".join(sb)