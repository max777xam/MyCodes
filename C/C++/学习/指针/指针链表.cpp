<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
struct ListNode
{
    int val;
    ListNode *next;
};
int main()
{
    struct ListNode a, b, c, d, e;
    a.val = 1;
    b.val = 2;
    c.val = 3;
    d.val = 4;
    e.val = 5;

    a.next = &b;
    b.next = &c;
    c.next = &d;
    d.next = &e;
    e.next = NULL;

    struct ListNode *head = &a;
    while (head)
    {
        printf("val=[%d]address=[%p]\n", head->val, head, head->next);
        head = head->next;
    }
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
struct ListNode
{
    int val;
    ListNode *next;
};
int main()
{
    struct ListNode a, b, c, d, e;
    a.val = 1;
    b.val = 2;
    c.val = 3;
    d.val = 4;
    e.val = 5;

    a.next = &b;
    b.next = &c;
    c.next = &d;
    d.next = &e;
    e.next = NULL;

    struct ListNode *head = &a;
    while (head)
    {
        printf("val=[%d]address=[%p]\n", head->val, head, head->next);
        head = head->next;
    }
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}