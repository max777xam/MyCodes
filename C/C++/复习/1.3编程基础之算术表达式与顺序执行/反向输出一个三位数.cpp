<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int num, reversedNum = 0;
    cin >> num;
    while (num > 0)
    {
        reversedNum = reversedNum * 10 + num % 10;
        num /= 10;
    }
    cout << setw(3) << setfill('0') << reversedNum << endl;
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int num, reversedNum = 0;
    cin >> num;
    while (num > 0)
    {
        reversedNum = reversedNum * 10 + num % 10;
        num /= 10;
    }
    cout << setw(3) << setfill('0') << reversedNum << endl;
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}