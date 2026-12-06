
import numpy as np
import matplotlib.pyplot as plt

midterm_range = np.array([0, 125])
final_range = np.array([0, 100])

# Load score data
class_kr = np.loadtxt('data/class_score_kr.csv', delimiter=',')
class_en = np.loadtxt('data/class_score_en.csv', delimiter=',')
data = np.vstack((class_kr, class_en))

# Estimate a line: final = slope * midterm + y_intercept
#   Each student gives one equation:  slope * midterm_i + y_intercept * 1 = final_i
#   Stacking all 94 of them gives  A @ x = b  with
#       A: 94 x 2 matrix whose columns are [midterm, 1]
#       x: [slope, y_intercept]           <- what we want
#       b: 94 x 1 vector of final scores
#   A is not square, so there is no exact inverse. The pseudo-inverse gives the
#   least-squares solution: the line with the smallest total squared error.
A = np.vstack((data[:,0], np.ones(len(data)))).T
b = data[:,1]
line = np.linalg.pinv(A) @ b

print(f'Estimated line: final = {line[0]:.3f} * midterm + {line[1]:.3f}')

# Predict scores
final = lambda midterm: line[0] * midterm + line[1]
while True:
    try:
        given = input('Q) Please input your midterm score (Enter or -1: exit)? ')
        if given == '' or float(given) < 0:
            break
        print(f'A) Your final score is expected to be {final(float(given)):.3f}.')
    except Exception as ex:
        print(f'Cannot answer the question. (message: {ex})')
        break

# Plot scores and the estimated line
plt.figure()
plt.plot(data[:,0], data[:,1], 'r.', label='The given data')
plt.plot(midterm_range, final(midterm_range), 'b-', label='Prediction')
plt.xlabel('Midterm scores')
plt.ylabel('Final scores')
plt.xlim(midterm_range)
plt.ylim(final_range)
plt.grid()
plt.legend()
plt.savefig('class_score_predict.png', dpi=150)
plt.show()
