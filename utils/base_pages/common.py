"""Shared page contracts. DOM selection stays in the two shell implementations."""

import re
from urllib.parse import urlsplit

from playwright.sync_api import expect

from utils.base_pages import UI_TIMEOUT_MS
from utils.base_pages.page_diagnostics import expectation_gate
from utils.base_pages.page_values import expect_text_or_readonly_value
from utils.date_utils import format_date
from utils.helper_utils import label_pattern


_UNSET = object()


def expect_url(page, url, timeout):
    pattern = url if isinstance(url, re.Pattern) else re.compile(re.escape(url))
    expectation_gate(page, "url")
    expect(page).to_have_url(pattern, timeout=timeout)


def _whitespace_agnostic_pattern(value, *, exact=False):
    """Matndagi barcha whitespace'ni ixtiyoriy qiladigan regex qaytaradi."""
    if isinstance(value, re.Pattern):
        return value
    normalized = re.sub(r"\s+", "", str(value))
    body = r"\s*".join(re.escape(char) for char in normalized)
    return re.compile(rf"^\s*{body}\s*$" if exact else body)


def values_list(values):
    if values is _UNSET:
        return []
    if isinstance(values, str):
        return [values]
    try:
        return [str(item) for item in values]
    except TypeError:
        return [str(values)]


class CommonPage:
    """Same option, selection and assertion semantics across legacy and A2."""

    def _validate_options(self, method, **options):
        """Public helper flag/index/timeout kontrakti; ikkala page'da bir xil."""
        for name, value in options.items():
            if value is _UNSET:
                continue
            if name in {"index", "row_index"}:
                if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                    raise ValueError(f"{method}(): {name} manfiy bo'lmagan int bo'lishi kerak")
            elif name in {"timeout", "delay"}:
                if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
                    raise ValueError(f"{method}(): {name} manfiy bo'lmagan son bo'lishi kerak")
            elif not isinstance(value, bool):
                raise TypeError(f"{method}(): {name} bool bo'lishi kerak")

    @staticmethod
    def date(value="today", *, days=0, date_format="%d.%m.%Y"):
        """Testlarda ishlatish uchun hisoblangan sanani matn ko'rinishida qaytaradi.
        value:
            Hisoblash uchun boshlang'ich sana. Quyidagilarni qabul qiladi:

            - ``"today"`` — bugungi sana;
            - ``"yesterday"`` / ``"previous_day"`` — kechagi sana;
            - ``"tomorrow"`` / ``"next_day"`` — ertangi sana;
            - ``"first_day"`` / ``"month_start"`` — joriy oyning boshi;
            - ``"last_day"`` / ``"month_end"`` — joriy oyning oxiri;
            - ``date`` yoki ``datetime`` obyekti;
            - ``DD.MM.YYYY``, ``YYYY-MM-DD``, ``DD/MM/YYYY`` yoki
              ``DD-MM-YYYY`` formatidagi sana matni.
        days:
            Boshlang'ich sanaga qo'shiladigan kunlar soni. Musbat qiymat
            keyingi, manfiy qiymat oldingi sanani qaytaradi.
        date_format:
            Natija formati. Python ``strftime`` formati yoki
            ``DD.MM.YYYY``, ``YYYY-MM-DD``, ``DD/MM/YYYY``,
            ``DD-MM-YYYY`` aliaslaridan biri.
        """
        return format_date(value, days=days, date_format=date_format)

    def _resolve_root(self, root):
        """``root`` selector stringini Locatorga aylantiradi; None bo'lsa Page qaytaradi."""
        if root is None:
            return self.page
        return self.page.locator(root) if isinstance(root, str) else root

    def _label_pattern(self, label):
        return label_pattern(label)

    def hide_ui(self, locator, *, remove=False):
        """Berilgan selector/Locator topgan yordamchi UI elementlarini bloklaydi.

        Chat, onboarding kabi test flowiga tegishli bo'lmagan floating widgetlar
        pointer event'ni ushlab qolmasligi uchun ishlatiladi. ``remove=True``
        bo'lsa elementlar DOMdan ham olib tashlanadi; aks holda faqat yashiriladi.
        Nechta elementga amal qilinganini qaytaradi.
        """
        self._validate_options(
            'hide_ui',
            remove=remove,
        )
        target = self.page.locator(locator) if isinstance(locator, str) else locator
        return target.evaluate_all(
            """(elements, remove) => {
                for (const element of elements) {
                    if (remove) {
                        element.remove();
                        continue;
                    }
                    element.style.setProperty('display', 'none', 'important');
                    element.style.setProperty('visibility', 'hidden', 'important');
                    element.style.setProperty('pointer-events', 'none', 'important');
                    element.setAttribute('aria-hidden', 'true');
                }
                return elements.length;
            }""",
            remove,
        )

    def _validate_grid(self, *, text, contains, state, checkbox, click, return_bool, remove_spaces):
        self._validate_options(
            'grid',
            click=click,
            return_bool=return_bool,
            remove_spaces=remove_spaces,
        )
        if checkbox not in (None, "row", "all"):
            raise ValueError('grid(checkbox=...): "row" yoki "all" bo\'lishi kerak')
        if state not in (None, "empty"):
            raise ValueError('grid(state=...): faqat "empty" qo\'llanadi')
        if state is not None and (text is not None or contains or click or checkbox is not None):
            raise ValueError("grid(state=...) qator/click/checkbox amallari bilan birga ishlatilmaydi")
        if return_bool and (contains or click or checkbox is not None):
            raise ValueError("grid(return_bool=True) contains/click/checkbox bilan birga ishlatilmaydi")
        if checkbox == "all" and (text is not None or contains or click):
            raise ValueError('grid(checkbox="all") text/contains/click bilan birga ishlatilmaydi')
        if text is None and contains:
            raise ValueError("grid(*contains) uchun text berilishi kerak")
        if click and text is None:
            raise ValueError("grid(click=True) uchun text berilishi kerak")
        if checkbox == "row" and text is None:
            raise ValueError('grid(checkbox="row") uchun text berilishi kerak')
        if text is None and state is None and checkbox is None:
            raise ValueError("grid(): text, state yoki checkbox dan bittasini bering")

    def _multiselect_root(
        self, *, root, label, name, placeholder, value, remove, select_first,
        clear, return_value, index, close, exact, timeout,
    ):
        self._validate_options(
            'multiselect',
            return_value=return_value,
            clear=clear,
            select_first=select_first,
            index=index,
            close=close,
            exact=exact,
            timeout=timeout,
        )
        if remove is not None and (not isinstance(remove, str) or not remove.strip()
                                   or clear or select_first or value is not _UNSET):
            raise ValueError("multiselect(): remove needs one chip name and no other selection action")
        if select_first and value is not _UNSET:
            raise ValueError("multiselect(): select_first va value birga berilmaydi")
        if sum(source is not None for source in (label, name, placeholder)) != 1:
            raise ValueError("multiselect(): label, name yoki placeholder dan aynan bittasini bering")
        return self._resolve_root(root)

    def _lookup_options(
        self, *, option_contains, select_first, value, search_text, stop_after_select, return_value,
        root,
    ):
        if isinstance(option_contains, str):
            option_contains = (option_contains,)
        if not isinstance(option_contains, (tuple, list)) or any(
            not isinstance(text, str) or not text.strip() for text in option_contains
        ):
            raise TypeError("b_input(): option_contains non-empty matn yoki matnlar ro'yxati bo'lishi kerak")
        if option_contains and (select_first or (value is _UNSET and not search_text)):
            raise ValueError("b_input(): option_contains aniq value/search_text bilan ishlatiladi")
        if stop_after_select and return_value:
            raise ValueError("b_input(): stop_after_select va return_value birga berilmaydi")
        root = self._resolve_root(root)
        return option_contains, root

    def _validate_grid_setting(self, *, menu_name, field_name, search_name, timeout):
        self._validate_options(
            'grid_setting',
            timeout=timeout,
        )
        for argument_name, value in (("menu_name", menu_name), ("field_name", field_name)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"grid_setting(): {argument_name} bo'sh bo'lmagan string bo'lishi kerak")
        if search_name is not None and (not isinstance(search_name, str) or not search_name.strip()):
            raise ValueError("grid_setting(): search_name None yoki bo'sh bo'lmagan string bo'lishi kerak")

    def _input_root(
        self, *, root, locator, label, ng_model, placeholder, index,
        row_index, row_text, clear, press_tab, return_value,
    ):
        self._validate_options(
            'input',
            return_value=return_value,
            index=index,
            row_index=row_index,
            clear=clear,
            press_tab=press_tab,
        )
        root = self._resolve_root(root)
        sources = sum(
            source is not None for source in (locator, label, ng_model, placeholder)
        )
        if sources != 1:
            raise ValueError(
                "input(): locator, label, ng_model yoki placeholder dan aynan bittasini bering"
            )

        if row_text is not None:
            if not isinstance(label, str) or not label.strip():
                raise ValueError("input(): row_text uchun ustun nomi (label) kerak")
            if not isinstance(row_text, str) or not row_text.strip():
                raise ValueError("input(): row_text bo‘sh bo‘lmagan matn bo‘lishi kerak")
            if index or row_index:
                raise ValueError("input(): row_text bilan index yoki row_index ishlatilmaydi")
        if row_index and label is None:
            raise ValueError("row_index uchun jadval ustuni label bilan berilishi kerak")
        return root

    def _route_parts(self, *, route, timeout):
        self._validate_options('open_route', timeout=timeout)
        target = urlsplit(route)
        route_path = target.path.strip('/')
        if target.scheme or target.netloc or target.fragment or not route_path or '..' in route_path.split('/'):
            raise ValueError('open_route(): relative app route berilishi kerak')
        current = urlsplit(self.page.url)
        return target, route_path, current

    def _validate_radio(self, *, press, click, expect_checked, return_value, index):
        if press is not None and press not in ("Space", "Enter", "Tab", "Shift+Tab"):
            raise ValueError("radio(): press must be Space, Enter, Tab or Shift+Tab")
        if click and press is not None:
            raise ValueError("radio(): choose either click or press")
        self._validate_options(
            'radio',
            click=click,
            expect_checked=expect_checked,
            return_value=return_value,
            index=index,
        )

    def _expect_route(self, *, route_path, target, heading, timeout):
        from utils.base_pages.auto_base_page import AutoBasePage

        expected_route = f'/{route_path}' + (f'?{target.query}' if target.query else '')
        AutoBasePage(self.page).expect_page(
            heading=heading, url=re.compile(re.escape(expected_route) + r'$'), timeout=timeout,
        )

    def _validate_filial(self, *, name, first_filial, timeout):
        self._validate_options(
            'switch_filial',
            timeout=timeout,
            first_filial=first_filial,
        )
        if first_filial and name is not None:
            raise ValueError("switch_filial(): name va first_filial=True birga berilmaydi")
        if not first_filial and name is None:
            raise ValueError("switch_filial(): name yoki first_filial=True berilishi kerak")

    def _matching_options(self, *, options, option_text, exact, option_contains):
        option_matcher = (
            re.compile(rf"^\s*{re.escape(option_text)}\s*$")
            if exact else re.compile(re.escape(option_text))
        )
        option = options.filter(has_text=option_matcher).or_(
            options.filter(has=self.page.get_by_text(option_matcher))
        )
        if exact:
            # Product nomi metadata bilan bitta elementda turishi mumkin.
            # Butun row emas, alohida text node ham exact mos keladi.
            parts = option_text.split("'")
            text_literal = (
                "concat(" + ", \"'\", ".join(f"'{part}'" for part in parts) + ")"
                if len(parts) > 1 else f"'{option_text}'"
            )
            option = option.or_(options.filter(has=self.page.locator(
                f"xpath=.//*[text()[normalize-space(.)={text_literal}]]"
            )))
        for text in option_contains:
            option = option.filter(has_text=text)
        return option

    def _lookup_result(
        self, *, search, value, expect_value, select_first, has_search_query, exact,
        timeout, return_value,
    ):
        expected = expect_value
        if expected is _UNSET and value is not _UNSET and not select_first and not has_search_query:
            expected = str(value)
        if expected is not _UNSET:
            if isinstance(expected, str):
                expected = (
                    re.compile(rf"^\s*{re.escape(expected)}\s*$")
                    if exact else re.compile(re.escape(expected))
                )
            expect(search).to_have_value(expected, timeout=timeout)

        if return_value:
            return search.input_value()
        return search

    def _open_link(self, *, link, timeout):
        expect(link).to_have_count(1, timeout=timeout)
        self._click_visible(target=link, timeout=timeout)
        self.wait_for_loader(timeout=timeout)
        return link

    def _expect_content(self, *, content, values, include_input_values, timeout):
        if content is self.page:
            content = self.page.locator("body")
        expect(content).to_be_visible(timeout=timeout)
        for value in values:
            if value:
                if include_input_values:
                    expect_text_or_readonly_value(self.page, content, value, timeout=timeout)
                else:
                    expect(content).to_contain_text(value, timeout=timeout)

    def _select_visible_option(self, *, option, timeout):
        expect(option).to_be_visible(timeout=timeout)
        selected_values = [" ".join(option.inner_text(timeout=timeout).split())]
        option.click(timeout=timeout)
        return selected_values

    def _click(self, *, name, locator, role, exact, index, root, timeout):
        self._validate_options("click", exact=exact, index=index, timeout=timeout)
        if (name is not None) + (locator is not None) != 1:
            raise ValueError("click(): name yoki locator dan aynan bittasini bering")
        if locator is not None:
            target = self._resolve_root(root).locator(locator) if isinstance(locator, str) else locator
        else:
            target = self._role_target(root=self._resolve_root(root), role=role, name=name, exact=exact)
        return self._click_visible(target=target.nth(index), timeout=timeout)

    def _role_target(self, *, root, role, name, exact):
        return root.get_by_role(role, name=name, exact=exact)

    def _click_visible(self, *, target, timeout):
        expect(target).to_be_visible(timeout=timeout)
        target.click(timeout=timeout)
        return target

    def _click_menu_item(self, *, target, timeout):
        expect(target).to_have_count(1, timeout=timeout)
        target.click(timeout=timeout)
        return target

    def _input_result(self, *, input_el, expected, return_value):
        if expected is not _UNSET:
            expect(input_el).to_have_value(expected, timeout=UI_TIMEOUT_MS)
        if return_value:
            return input_el.input_value()
        return input_el

    def _named_grid_row(self, *, rows, row_text, timeout):
        text = self.page.get_by_text(row_text, exact=True).filter(visible=True)
        row = rows.filter(has=text, visible=True)
        expect(row).to_have_count(1, timeout=timeout)
        return row
