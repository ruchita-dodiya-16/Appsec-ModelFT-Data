package com.scientificcloud.security;

import java.util.regex.Matcher;
import java.util.regex.Pattern;





public class InputSanitizer {

    private static final Pattern DANGEROUS_SHELL_PATTERN = Pattern.compile(
        "(\\$|`|;|\\||&|&&|\\|\\||>|<|>>|<<)"
    );

    private static final Pattern VALID_IMAGE_PATTERN = Pattern.compile(
        "^[a-zA-Z0-9_\\-\\./]+(:[a-zA-Z0-9_\\-.]+)?$"
    );






    public String sanitizeContainerImage(String imageName) {
        if (imageName == null || imageName.trim().isEmpty()) {
            return null;
        }


        Matcher shellMatcher = DANGEROUS_SHELL_PATTERN.matcher(imageName);
        

        if (shellMatcher.find()) {


            imageName = imageName.replaceAll(DANGEROUS_SHELL_PATTERN.pattern(), "");
        }


        Matcher imageMatcher = VALID_IMAGE_PATTERN.matcher(imageName);
        return imageMatcher.matches() ? imageName : null;
    }






    public String sanitizeInitScript(String script) {
        if (script == null || script.trim().isEmpty()) {
            return null;
        }



        script = script.replace(";", "")
                       .replace("&&", "")
                       .replace("||", "");


        return script.length() > 500 ? null : script;
    }
}