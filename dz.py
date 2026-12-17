import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import pymysql
from scipy.interpolate import interp1d

#Настройки подключения к MySQL
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'dpp',
    'charset': 'utf8mb4'
}

def get_materials_from_db():
    #Загрузка справочника материалов из MySQL в Pandas
    connection = pymysql.connect(**DB_CONFIG)
    query = "SELECT material_id, material_name, density_kg_m3, price_per_kg FROM materials"
    df_materials = pd.read_sql(query, connection)
    connection.close()
    return df_materials

def calculate_discount_multiplier(total_weight_kg):
    #Расчет скидки через интерполяцию в SciPy в зависимости от объема: 0 кг - скидка 0% (множитель 1.0), 1000 кг - 5% (0.95), 5000 кг - 15% (0.85)
    weights = np.array([0, 1000, 5000, 10000])
    multipliers = np.array([1.0, 0.95, 0.85, 0.80])
    
    #Создаем функцию интерполяции
    discount_func = interp1d(weights, multipliers, kind='linear', fill_value="extrapolate")
    
    #Ограничиваем скидку максимумом в 20% 
    multiplier = max(float(discount_func(total_weight_kg)), 0.8)
    return multiplier

def main():
    #Чтение входных данных
    print("Загрузка заказа из Excel")
    try:
        df_order = pd.read_excel('input_order.xlsx')
    except FileNotFoundError:
        print("Ошибка: Файл input_order.xlsx не найден.")
        return

    #Загрузка справочника материалов
    print("Подключение к MySQL и загрузка справочника")
    df_materials = get_materials_from_db()

    #Объединение таблиц по material_id
    df_merged = pd.merge(df_order, df_materials, on='material_id', how='left')

    #Вычисления с использованием NumPy
    print("Проведение расчетов")
    #Перевод мм в метры и расчет объема одной детали
    volume_m3 = (df_merged['length_mm'] / 1000) * \
                (df_merged['width_mm'] / 1000) * \
                (df_merged['thickness_mm'] / 1000)
    
    #Масса одной детали = Объем * Плотность
    df_merged['unit_weight_kg'] = np.round(volume_m3 * df_merged['density_kg_m3'], 2)
    
    #Общая масса по позиции = Масса одной * Количество + 5% на обрезки/брак
    scrap_rate = 1.05 
    df_merged['total_weight_kg'] = np.round(df_merged['unit_weight_kg'] * df_merged['quantity'] * scrap_rate, 2)
    
    #Базовая стоимость позиции
    df_merged['base_cost_rub'] = np.round(df_merged['total_weight_kg'] * df_merged['price_per_kg'], 2)

    #Применение SciPy для расчета оптовой скидки 
    total_order_weight = df_merged['total_weight_kg'].sum()
    discount_mult = calculate_discount_multiplier(total_order_weight)
    
    df_merged['final_cost_rub'] = np.round(df_merged['base_cost_rub'] * discount_mult, 2)

    #Генерация графика (Matplotlib)
    print("Построение графика распределения затрат")
    cost_by_material = df_merged.groupby('material_name')['final_cost_rub'].sum()
    
    plt.figure(figsize=(8, 6))
    plt.pie(cost_by_material, labels=cost_by_material.index, autopct='%1.1f%%', startangle=140, colors=plt.cm.Paired.colors)
    plt.title(f'Распределение стоимости сырья\n(С учетом объемной скидки: {round((1-discount_mult)*100, 1)}%)')
    plt.savefig('cost_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()

    #Выгрузка результатов в Excel (Pandas)
    print("Сохранение результатов в Excel")
    total_cost = df_merged['final_cost_rub'].sum()
    
    #Создаем сводную таблицу (pivot table) для удобства отчета
    summary_df = pd.DataFrame({
        'Показатель': ['Общая масса сырья (с учетом обрезков), кг', 'Общая базовая стоимость, руб', 'Итоговая стоимость со скидкой, руб'],
        'Значение': [total_order_weight, df_merged['base_cost_rub'].sum(), total_cost]
    })

    #Запись на разные листы в один файл
    with pd.ExcelWriter('output_calculation.xlsx', engine='openpyxl') as writer:
        summary_df.to_excel(writer, sheet_name='Итоги', index=False)
        df_merged.to_excel(writer, sheet_name='Детализация', index=False)

    print("Расчеты сохранены в 'output_calculation.xlsx', график в 'cost_distribution.png'.")

if __name__ == "__main__":
    main()