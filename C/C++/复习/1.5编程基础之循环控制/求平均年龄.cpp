<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int n;
    cin >> n;
    int a[101];
    float sum = 0;
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
        sum += a[i];
    }
    cout << fixed << setprecision(2) << sum / n << endl;
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int n;
    cin >> n;
    int a[101];
    float sum = 0;
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
        sum += a[i];
    }
    cout << fixed << setprecision(2) << sum / n << endl;
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}