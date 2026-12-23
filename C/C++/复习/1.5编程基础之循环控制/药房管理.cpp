<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int m, n;
    cin >> m >> n;
    int sum = 0;
    int cnt = 0;
    for (int i = 1; i <= n; i++)
    {
        int a;
        cin >> a;
        sum += a;
        if (sum > m)
        {
            cnt++;
            sum -= a;
            continue;
        }
    }
    cout << cnt << endl;
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int m, n;
    cin >> m >> n;
    int sum = 0;
    int cnt = 0;
    for (int i = 1; i <= n; i++)
    {
        int a;
        cin >> a;
        sum += a;
        if (sum > m)
        {
            cnt++;
            sum -= a;
            continue;
        }
    }
    cout << cnt << endl;
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}