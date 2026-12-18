#include <iostream>
using namespace std;

int sum(int a, int b) { return a + b; }
int sub(int a, int b) { return a - b; }
int mul(int a, int b) { return a * b; }

int display(int (*fp)(int, int), int a, int b)
{
    return fp(a, b);
}

int main()
{
    int a = 10;
    int b = 5;
    cout << display(&sum, a, b) << endl;
    cout << display(&sub, a, b) << endl;
    cout << display(&mul, a, b) << endl;
    return 0;
}
