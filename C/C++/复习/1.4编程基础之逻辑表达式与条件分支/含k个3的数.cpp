<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int m, k;
    cin >> m >> k;
    int cnt = 0;
    if (m % 19 == 0)
    {
        while (m)
        {
            if (m % 10 == 3)
                cnt++;
            m /= 10;
        }
        if (cnt == k)
            cout << "YES" << endl;
        else
            cout << "NO" << endl;
    }
    else
        cout << "NO" << endl;
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int m, k;
    cin >> m >> k;
    int cnt = 0;
    if (m % 19 == 0)
    {
        while (m)
        {
            if (m % 10 == 3)
                cnt++;
            m /= 10;
        }
        if (cnt == k)
            cout << "YES" << endl;
        else
            cout << "NO" << endl;
    }
    else
        cout << "NO" << endl;
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}