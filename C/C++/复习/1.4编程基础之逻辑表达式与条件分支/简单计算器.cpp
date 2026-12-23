<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    char op;
    int a, b;
    cin >> a >> b >> op;
    switch (op)
    {
    case '+':
        cout << a + b << endl;
        break;
    case '-':
        cout << a - b << endl;
        break;
    case '*':
        cout << a * b << endl;
        break;
    case '/':
        if (b == 0)
        {
            cout << "Divided by zero!" << endl;
            break;
        }
        else
        {
            cout << a / b << endl;
            break;
        }
    default:
        cout << "Invalid operator!" << endl;
        break;
    }
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    char op;
    int a, b;
    cin >> a >> b >> op;
    switch (op)
    {
    case '+':
        cout << a + b << endl;
        break;
    case '-':
        cout << a - b << endl;
        break;
    case '*':
        cout << a * b << endl;
        break;
    case '/':
        if (b == 0)
        {
            cout << "Divided by zero!" << endl;
            break;
        }
        else
        {
            cout << a / b << endl;
            break;
        }
    default:
        cout << "Invalid operator!" << endl;
        break;
    }
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}