<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    long int n;
    cin >> n;
    while (n != 1)
    {
        if (n % 2 == 0)
        {
            cout << n << "/" << 2 << "=" << n / 2 << endl;
            n /= 2;
        }
        else
        {
            cout << n << "*3+1=" << n * 3 + 1 << endl;
            n = n * 3 + 1;
        }
    }
    cout << "End" << endl;
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    long int n;
    cin >> n;
    while (n != 1)
    {
        if (n % 2 == 0)
        {
            cout << n << "/" << 2 << "=" << n / 2 << endl;
            n /= 2;
        }
        else
        {
            cout << n << "*3+1=" << n * 3 + 1 << endl;
            n = n * 3 + 1;
        }
    }
    cout << "End" << endl;
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}