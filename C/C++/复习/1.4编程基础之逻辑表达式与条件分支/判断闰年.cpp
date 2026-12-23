<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int year;
    cin >> year;
    if (year == 3200)
    {
        cout << "N";
    }
    else if ((year % 4 == 0 && year % 100 != 0) || year % 400 == 0)
    {
        cout << "Y";
    }
    else
    {
        cout << "N";
    }
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int year;
    cin >> year;
    if (year == 3200)
    {
        cout << "N";
    }
    else if ((year % 4 == 0 && year % 100 != 0) || year % 400 == 0)
    {
        cout << "Y";
    }
    else
    {
        cout << "N";
    }
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}