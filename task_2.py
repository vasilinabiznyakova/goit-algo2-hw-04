from trie import Trie


class Homework(Trie):
    def count_words_with_suffix(self, pattern) -> int:
        if not isinstance(pattern, str):
            raise TypeError("pattern must be a string")

        count = 0

        def dfs(node, path_chars):
            nonlocal count
            if node.value is not None:
                word = "".join(path_chars)
                if word.endswith(pattern):
                    count += 1
            for ch, child in node.children.items():
                path_chars.append(ch)
                dfs(child, path_chars)
                path_chars.pop()

        if getattr(self, "size", 0) == 0:
            return 0

        dfs(self.root, [])
        return count

    def has_prefix(self, prefix) -> bool:
        if not isinstance(prefix, str):
            raise TypeError("prefix must be a string")

        if prefix == "":
            return getattr(self, "size", 0) > 0

        current = self.root
        for ch in prefix:
            nxt = current.children.get(ch)
            if nxt is None:
                return False
            current = nxt

        if current.value is not None:
            return True

        stack = list(current.children.values())
        while stack:
            node = stack.pop()
            if node.value is not None:
                return True
            stack.extend(node.children.values())
        return False


if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    assert trie.count_words_with_suffix("e") == 1
    assert trie.count_words_with_suffix("ion") == 1
    assert trie.count_words_with_suffix("a") == 1
    assert trie.count_words_with_suffix("at") == 1
    assert trie.has_prefix("app") is True
    assert trie.has_prefix("bat") is False
    assert trie.has_prefix("ban") is True
    assert trie.has_prefix("ca") is True

    print("All checks passed.")
