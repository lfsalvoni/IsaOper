#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	Cookie
# Ubicación:		DigikolStd
# Descripción: 		Administra los cookies
# Version:		1.00
# Fecha de Release:	02 de Febrero de 2006
# Autor:		Diego Arcusin
##############################################################################
package Std::Cookie;

use strict;

use CGI;
use CGI::Carp qw(fatalsToBrowser);

sub new{
	my $class = shift;
	my $vencimiento = shift;

	my $object = {};
		
	bless $object, $class;
	
	return $object;
}

sub get {

    # If the HTTP_COOKIE environment variable has been set by the call to    #
    # this script, meaning the browser sent some cookies to us, continue.    #

	my @Cookie_Decode_Chars = ('\+', '\%3A\%3A', '\%26', '\%3D', '\%2C', '\%3B', '\%2B', '\%25');
	
	my %Cookie_Decode_Chars = ('\+',       ' ',
		                        '\%3A\%3A', '::',
		                        '\%26',     '&',
		                        '\%3D',     '=',
		                        '\%2C',     ',',
		                        '\%3B',     ';',
		                        '\%2B',     '+',
		                        '\%25',     '%');

	my $cookies;

    if ($ENV{'HTTP_COOKIE'}) {

            # For each cookie that was sent to us by the browser, split the  #
            # cookie name and value pairs and set the cookie name key in the #
            # associative array %Cookies equal to the value of that cookie.  #
            # Also set the coxokie flag to 1, since we set some cookies.      #

            foreach (split(/; /,$ENV{'HTTP_COOKIE'})) {
                (my $cookie,my $value) = split(/=/);

                # Decode any URL encoding which was done when the compressed #
                # cookie was set.                                            #

                foreach my $char (@Cookie_Decode_Chars) {
                    $cookie =~ s/$char/$Cookie_Decode_Chars{$char}/g;
                    $value =~ s/$char/$Cookie_Decode_Chars{$char}/g;
                }

                $cookies->{$cookie} = $value;
            }
        }

    return $cookies;
}

sub set {
	my $object= shift;
	my $clave= shift;
	my $valor= shift;

	
	my @Cookie_Encode_Chars = ('\%', '\+', '\;', '\,', '\=', '\&', '\:\:', '\s');

	my %Cookie_Encode_Chars = ('\%',   '%25',
		                        '\+',   '%2B',
		                        '\;',   '%3B',
		                        '\,',   '%2C',
		                        '\=',   '%3D',
		                        '\&',   '%26',
		                        '\:\:', '%3A%3A',
		                        '\s',   '+');

    foreach my $char (@Cookie_Encode_Chars) {
        $clave =~ s/$char/$Cookie_Encode_Chars{$char}/g;
        $valor =~ s/$char/$Cookie_Encode_Chars{$char}/g;
    }

	print "Set-Cookie: $clave=$valor; expires=Wed, 29-Dic-2100 00:00:00 GMT; path=/\n";
		
	return 1;
}

1;
