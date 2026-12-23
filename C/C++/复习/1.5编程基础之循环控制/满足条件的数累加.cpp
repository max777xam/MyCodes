<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int x, y, sum = 0;
    cin >> x >> y;
    for (int i = x; i <= y; i++)
    {
        if (i % 17 == 0)
        {
            sum += i;
        }
    }
    cout << sum << endl;
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int x, y, sum = 0;
    cin >> x >> y;
    for (int i = x; i <= y; i++)
    {
        if (i % 17 == 0)
        {
            sum += i;
        }
    }
    cout << sum << endl;
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}