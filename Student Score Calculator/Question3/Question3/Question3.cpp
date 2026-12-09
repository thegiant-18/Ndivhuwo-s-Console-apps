#include <iostream>

using namespace std;

int main() {
	//Declare the variables
	const int SIZE = 5;
	int score[SIZE];
	int index;
	int total = 0;
	double average = 0;
	int minimum = score[0];
	int maximum = score[0];

	//Prompt user to enter scores for each student
	for (index = 0; index < SIZE; index++) {
		cout << "Enter the score for Student " << (index + 1) << ": ";
		cin >> score[index];
	}

	//Display the entered scores
	cout << endl << "Score entered: " << endl;
	for (index = 0; index < SIZE; index++) {
		cout << score[index] << endl;
	}

	//Calculate the total and average
	for (int i = 0; i < SIZE; i++) {
		total += score[i];
		//Update minimum and Maximum
		if (score[i] < minimum) {
			minimum = score[i];
		}
		if (score[i] > maximum) {
			maximum = score[i];
		}
	}

	average = static_cast<double>(total) / SIZE;
	//Display the results of the output
	cout << "Average score: " << average << endl;
	cout << "Maximum: " << maximum << endl;
	cout << "Minimum: " << minimum << endl;

	return 0;
}