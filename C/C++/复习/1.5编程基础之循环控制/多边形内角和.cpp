<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int n;
    cin >> n;
    int sum = n * (n - 2) * 180 / n;
    int a[1001];
    for (int i = 1; i <= n - 1; i++)
    {
        cin >> a[i];
        sum -= a[i];
    }
    cout << sum << endl;
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int n;
    cin >> n;
    int sum = n * (n - 2) * 180 / n;
    int a[1001];
    for (int i = 1; i <= n - 1; i++)
    {
        cin >> a[i];
        sum -= a[i];
    }
    cout << sum << endl;
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}