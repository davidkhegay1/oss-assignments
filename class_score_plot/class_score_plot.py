import matplotlib.pyplot as plt

# Colors for the two classes
BLUE   = '#2a78d6' # Korean class
ORANGE = '#eb6834' # English class

def read_data(filename):
    data = []
    with open(filename, 'r') as f:
        for line in f.readlines():
            if not line.startswith('#'): # If 'line' is not a header
                data.append([int(word) for word in line.split(',')])
    return data

if __name__ == '__main__':
    # Load score data
    class_kr = read_data('data/class_score_kr.csv')
    class_en = read_data('data/class_score_en.csv')

    # Step #0) Prepare midterm, final, and total scores
    midterm_kr, final_kr = zip(*class_kr)
    total_kr = [40/125*midterm + 60/100*final for (midterm, final) in class_kr]
    midterm_en, final_en = zip(*class_en)
    total_en = [40/125*midterm + 60/100*final for (midterm, final) in class_en]

    # Step #1) Plot midterm/final scores as points
    plt.figure()
    plt.plot(midterm_kr, final_kr, '.', color=BLUE,   label='Korean')
    plt.plot(midterm_en, final_en, '+', color=ORANGE, label='English')
    plt.xlabel('Midterm scores')
    plt.ylabel('Final scores')
    plt.axis([0, 125, 0, 100])
    plt.grid()
    plt.legend()
    plt.savefig('class_score_scatter.png', dpi=150)

    # Step #2) Plot total scores as a histogram
    plt.figure()
    plt.hist(total_kr, bins=20, range=(0, 100), color=BLUE, alpha=0.75,
             edgecolor='white', linewidth=1.2, label='Korean')
    plt.hist(total_en, bins=20, range=(0, 100), color=ORANGE, alpha=0.65,
             edgecolor='white', linewidth=1.2, label='English')
    plt.xlabel('Total scores')
    plt.ylabel('The number of students')
    plt.legend()
    plt.savefig('class_score_hist.png', dpi=150)

    plt.show()
