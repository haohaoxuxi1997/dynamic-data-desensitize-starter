package com.desensitize.starter;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.desensitize.starter.context.DesensitizeContext;
import com.desensitize.starter.context.DesensitizeContextFilter;
import jakarta.servlet.ServletException;
import org.junit.jupiter.api.Test;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.mock.web.MockHttpServletResponse;

class DesensitizeContextFilterTest {
    @Test
    void filterClearsContextWhenDownstreamChainThrows() {
        DesensitizeContextFilter filter = new DesensitizeContextFilter();
        MockHttpServletRequest request = new MockHttpServletRequest("GET", "/test");
        request.addHeader("X-Role", "analyst");
        MockHttpServletResponse response = new MockHttpServletResponse();

        assertThatThrownBy(() -> filter.doFilter(request, response, (req, res) -> {
            assertThat(DesensitizeContext.getRole()).isEqualTo("analyst");
            throw new ServletException("controlled test failure");
        })).isInstanceOf(ServletException.class);

        assertThat(DesensitizeContext.isEmpty()).isTrue();
    }
}
