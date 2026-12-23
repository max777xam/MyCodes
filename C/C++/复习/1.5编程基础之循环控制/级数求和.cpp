<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    double sum = 0.0;
    int x;
    cin >> x;
    for (int i = 1;; i++)
    {
        sum += 1.0 / i;
        if (sum > x)
        {
            cout << i << endl;
            break;
        }
    }
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    double sum = 0.0;
    int x;
    cin >> x;
    for (int i = 1;; i++)
    {
        sum += 1.0 / i;
        if (sum > x)
        {
            cout << i << endl;
            break;
        }
    }
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}