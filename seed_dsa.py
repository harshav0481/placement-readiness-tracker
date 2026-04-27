"""Seed DSA questions for the Placement Readiness Platform."""
from models import db, DSAQuestion

DSA_SEED = [
    # Top 15 (as requested)
    {"title": "Two Sum", "difficulty": "Easy", "company": "General", "topic": "Hash Maps", "description": "Given an array of integers and a target value, return the indices of the two numbers that add up to the target."},
    {"title": "Maximum Subarray", "difficulty": "Easy", "company": "General", "topic": "Arrays", "description": "Given an integer array nums, find the subarray with the largest sum, and return its sum."},
    {"title": "Valid Parentheses", "difficulty": "Easy", "company": "General", "topic": "Stacks", "description": "Given a string s containing just the characters '(', ')', '{', '}', '[' and ']', determine if the input string is valid."},
    {"title": "Merge Two Sorted Lists", "difficulty": "Easy", "company": "General", "topic": "Linked Lists", "description": "Merge two sorted linked lists and return it as a new sorted list. The new list should be made by splicing together the nodes of the first two lists."},
    {"title": "Binary Tree Inorder Traversal", "difficulty": "Easy", "company": "General", "topic": "Trees", "description": "Given the root of a binary tree, return the inorder traversal of its nodes' values."},
    {"title": "Detect Cycle in Linked List", "difficulty": "Easy", "company": "General", "topic": "Linked Lists", "description": "Given a linked list, determine if it has a cycle in it."},
    {"title": "LRU Cache", "difficulty": "Medium", "company": "General", "topic": "Hash Maps", "description": "Design a data structure that follows the constraints of a Least Recently Used (LRU) cache."},
    {"title": "Longest Substring Without Repeating Characters", "difficulty": "Medium", "company": "General", "topic": "Strings", "description": "Given a string s, find the length of the longest substring without repeating characters."},
    {"title": "Kth Largest Element", "difficulty": "Medium", "company": "General", "topic": "Sorting", "description": "Given an integer array nums and an integer k, return the kth largest element in the array."},
    {"title": "Word Break", "difficulty": "Medium", "company": "General", "topic": "Dynamic Programming", "description": "Given a string s and a dictionary of strings wordDict, return true if s can be segmented into a space-separated sequence of one or more dictionary words."},
    {"title": "Number of Islands", "difficulty": "Medium", "company": "General", "topic": "Graphs", "description": "Given an m x n 2D binary grid grid which represents a map of '1's (land) and '0's (water), return the number of islands."},
    {"title": "Climbing Stairs", "difficulty": "Easy", "company": "General", "topic": "Dynamic Programming", "description": "You are climbing a staircase. It takes n steps to reach the top. Each time you can either climb 1 or 2 steps. In how many distinct ways can you climb to the top?"},
    {"title": "Coin Change", "difficulty": "Medium", "company": "General", "topic": "Dynamic Programming", "description": "You are given an integer array coins representing coins of different denominations and an integer amount representing a total amount of money. Return the fewest number of coins that you need to make up that amount."},
    {"title": "Trapping Rain Water", "difficulty": "Hard", "company": "General", "topic": "Arrays", "description": "Given n non-negative integers representing an elevation map where the width of each bar is 1, compute how much water it can trap after raining."},
    {"title": "Median of Two Sorted Arrays", "difficulty": "Hard", "company": "General", "topic": "Arrays", "description": "Given two sorted arrays nums1 and nums2 of size m and n respectively, return the median of the two sorted arrays."},
    
    # 25 more questions for a total of 40 (Easy: 15, Medium: 15, Hard: 10)
    # Easy (8 more)
    {"title": "Reverse Linked List", "difficulty": "Easy", "company": "General", "topic": "Linked Lists", "description": "Given the root of a singly linked list, reverse the list, and return the reversed list."},
    {"title": "Best Time to Buy and Sell Stock", "difficulty": "Easy", "company": "General", "topic": "Arrays", "description": "You are given an array prices where prices[i] is the price of a given stock on the ith day. Return the maximum profit you can achieve from this transaction."},
    {"title": "Move Zeroes", "difficulty": "Easy", "company": "General", "topic": "Arrays", "description": "Given an integer array nums, move all 0's to the end of it while maintaining the relative order of the non-zero elements."},
    {"title": "Palindrome Number", "difficulty": "Easy", "company": "General", "topic": "Strings", "description": "Given an integer x, return true if x is a palindrome, and false otherwise."},
    {"title": "Symmetric Tree", "difficulty": "Easy", "company": "General", "topic": "Trees", "description": "Given the root of a binary tree, check whether it is a mirror of itself (i.e., symmetric around its center)."},
    {"title": "Single Number", "difficulty": "Easy", "company": "General", "topic": "Hash Maps", "description": "Given a non-empty array of integers nums, every element appears twice except for one. Find that single one."},
    {"title": "Valid Anagram", "difficulty": "Easy", "company": "General", "topic": "Strings", "description": "Given two strings s and t, return true if t is an anagram of s, and false otherwise."},
    {"title": "Binary Search", "difficulty": "Easy", "company": "General", "topic": "Searching", "description": "Given an array of integers nums which is sorted in ascending order, and an integer target, write a function to search target in nums."},
    
    # Medium (9 more)
    {"title": "Merge Intervals", "difficulty": "Medium", "company": "General", "topic": "Arrays", "description": "Given an array of intervals, merge all overlapping intervals, and return an array of the non-overlapping intervals."},
    {"title": "Three Sum", "difficulty": "Medium", "company": "General", "topic": "Arrays", "description": "Given an integer array nums, return all the triplets [nums[i], nums[j], nums[k]] such that i != j, i != k, and j != k, and nums[i] + nums[j] + nums[k] == 0."},
    {"title": "Container With Most Water", "difficulty": "Medium", "company": "General", "topic": "Arrays", "description": "You are given an integer array height of length n. There are n vertical lines drawn such that the two endpoints of the ith line are (i, 0) and (i, height[i]). Find two lines that together with the x-axis form a container, such that the container contains the most water."},
    {"title": "Search in Rotated Sorted Array", "difficulty": "Medium", "company": "General", "topic": "Searching", "description": "There is an integer array nums sorted in ascending order (with distinct values). Given the array nums after the possible rotation and an integer target, return the index of target if it is in nums, or -1 if it is not in nums."},
    {"title": "Remove Nth Node From End of List", "difficulty": "Medium", "company": "General", "topic": "Linked Lists", "description": "Given the head of a linked list, remove the nth node from the end of the list and return its head."},
    {"title": "Validate Binary Search Tree", "difficulty": "Medium", "company": "General", "topic": "Trees", "description": "Given the root of a binary tree, determine if it is a valid binary search tree (BST)."},
    {"title": "Rotting Oranges", "difficulty": "Medium", "company": "General", "topic": "Graphs", "description": "You are given an m x n grid where each cell can have one of three values: 0 (empty), 1 (fresh), or 2 (rotten). Return the minimum number of minutes that must elapse until no cell has a fresh orange."},
    {"title": "Longest Palindromic Substring", "difficulty": "Medium", "company": "General", "topic": "Strings", "description": "Given a string s, return the longest palindromic substring in s."},
    {"title": "Product of Array Except Self", "difficulty": "Medium", "company": "General", "topic": "Arrays", "description": "Given an integer array nums, return an array answer such that answer[i] is equal to the product of all the elements of nums except nums[i]."},

    # Hard (8 more)
    {"title": "Merge k Sorted Lists", "difficulty": "Hard", "company": "General", "topic": "Linked Lists", "description": "You are given an array of k linked-lists lists, each linked-list is sorted in ascending order. Merge all the linked-lists into one sorted linked-list and return it."},
    {"title": "Reverse Nodes in k-Group", "difficulty": "Hard", "company": "General", "topic": "Linked Lists", "description": "Given the head of a linked list, reverse the nodes of the list k at a time, and return the modified list."},
    {"title": "Minimum Window Substring", "difficulty": "Hard", "company": "General", "topic": "Sliding Window", "description": "Given two strings s and t of lengths m and n respectively, return the minimum window substring of s such that every character in t (including duplicates) is included in the window."},
    {"title": "Sliding Window Maximum", "difficulty": "Hard", "company": "General", "topic": "Sliding Window", "description": "You are given an array of integers nums, there is a sliding window of size k which is moving from the very left of the array to the very right. Return the max sliding window."},
    {"title": "Edit Distance", "difficulty": "Hard", "company": "General", "topic": "Dynamic Programming", "description": "Given two strings word1 and word2, return the minimum number of operations required to convert word1 to word2."},
    {"title": "Longest Valid Parentheses", "difficulty": "Hard", "company": "General", "topic": "Dynamic Programming", "description": "Given a string containing just the characters '(' and ')', return the length of the longest valid (well-formed) parentheses substring."},
    {"title": "N-Queens", "difficulty": "Hard", "company": "General", "topic": "Recursion", "description": "The n-queens puzzle is the problem of placing n queens on an n x n chessboard such that no two queens attack each other. Given an integer n, return all distinct solutions to the n-queens puzzle."},
    {"title": "Word Ladder", "difficulty": "Hard", "company": "General", "topic": "Graphs", "description": "A transformation sequence from word beginWord to word endWord using a dictionary wordList is a sequence of words beginWord -> s_1 -> s_2 -> ... -> s_k such that every adjacent pair of words differs by a single letter."},
]

def seed_dsa_questions(app):
    with app.app_context():
        if DSAQuestion.query.count() == 0:
            for q in DSA_SEED:
                db.session.add(DSAQuestion(**q))
            db.session.commit()
