import numpy as np

def read_csv(path: str) -> np.ndarray:
    """'parts,strength' CSV를 읽어 표준 필드명으로 정리해서 반환."""
    arr = np.genfromtxt(path, delimiter=',', names=True, dtype=None, encoding='utf-8')

    # 단일 행일 때 0-d가 되는 경우가 있어 1-d로 보정
    if arr.shape == ():
        arr = np.array([arr], dtype=arr.dtype)

    # 헤더 정규화 (BOM 제거, 공백 제거, 소문자화)
    raw_names = list(arr.dtype.names or [])
    norm_names = [n.replace('\ufeff', '').strip().lower() for n in raw_names]

    # 필요한 컬럼 위치 찾기
    try:
        p_idx = norm_names.index('parts')
        s_idx = norm_names.index('strength')
    except ValueError:
        raise ValueError(f"CSV 헤더에 'parts'와 'strength'가 있어야 합니다: {path} (found: {raw_names})")

    # 실제 컬럼 이름
    p_name = raw_names[p_idx]
    s_name = raw_names[s_idx]

    parts = arr[p_name]
    strength = arr[s_name].astype(float)

    # 표준화된 구조화 배열로 변환
    maxlen = int(max(len(x) for x in np.atleast_1d(parts))) if parts.size else 1
    dtype = [('parts', f'U{maxlen}'), ('strength', float)]
    out = np.empty(parts.shape[0], dtype=dtype)
    out['parts'] = parts
    out['strength'] = strength
    return out

def main():
    # 1) CSV 읽기
    a1 = read_csv('mars_base_main_parts-001.csv')
    a2 = read_csv('mars_base_main_parts-002.csv')
    a3 = read_csv('mars_base_main_parts-003.csv')

    # 2) 합치기
    merged = np.concatenate([a1, a2, a3])

    # 3) 부품별 평균 강도 계산
    unique_parts = np.unique(merged['parts'])
    results = []
    for p in unique_parts:
        vals = merged['strength'][merged['parts'] == p]
        results.append((p, float(vals.mean())))

    # 4) 평균 < 50만 저장 (예외 처리 포함)
    try:
        with open('parts_to_work_on.csv', 'w', encoding='utf-8') as f:
            f.write('parts,mean_strength\n')
            for name, mean_value in results:
                if mean_value < 50:
                    f.write(f'{name},{mean_value:.2f}\n')
    except Exception as e:
        print('파일 저장 중 오류:', e)

    print('완료: parts_to_work_on.csv 생성')

if __name__ == '__main__':
    main()
