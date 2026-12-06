def read_data(filename):
    data = []
    with open(filename, 'r') as f:
        for line in f.readlines():
            line = line.strip()                 # Remove '\n' at the end
            if not line or line.startswith('#'):
                continue                        # Skip the header
            data.append([int(word) for word in line.split(',')])
    return data

def calc_weighted_average(data_2d, weight):
    average = []
    for row in data_2d:
        total = 0
        for value, w in zip(row, weight):       # Pair each score with its weight
            total += value * w
        average.append(total)
    return average

def analyze_data(data_1d):
    n = len(data_1d)
    mean = sum(data_1d) / n

    sum2 = 0
    for datum in data_1d:
        sum2 += datum**2
    var = sum2 / n - mean**2                    # Var(X) = E(X^2) - mean^2

    ordered = sorted(data_1d)
    if n % 2 == 1:
        median = ordered[n // 2]                # Odd: the middle value
    else:
        median = (ordered[n // 2 - 1] + ordered[n // 2]) / 2

    return mean, var, median, min(data_1d), max(data_1d)

if __name__ == '__main__':
    data = read_data('data/class_score_en.csv')
    if data and len(data[0]) == 2: # Check 'data' is valid
        average = calc_weighted_average(data, [40/125, 60/100])

        # Write the analysis report as a markdown file
        with open('class_score_analysis.md', 'w') as report:
            report.write('### Individual Score\n\n')
            report.write('| Midterm | Final | Average |\n')
            report.write('| ------- | ----- | ----- |\n')
            for ((m_score, f_score), a_score) in zip(data, average):
                report.write(f'| {m_score} | {f_score} | {a_score:.3f} |\n')
            report.write('\n\n\n')

            report.write('### Examination Analysis\n')
            data_columns = {
                'Midterm': [m_score for m_score, _ in data],
                'Final'  : [f_score for _, f_score in data],
                'Average': average }
            for name, column in data_columns.items():
                mean, var, median, min_, max_ = analyze_data(column)
                report.write(f'* {name}\n')
                report.write(f'  * Mean: **{mean:.3f}**\n')
                report.write(f'  * Variance: {var:.3f}\n')
                report.write(f'  * Median: **{median:.3f}**\n')
                report.write(f'  * Min/Max: ({min_:.3f}, {max_:.3f})\n')