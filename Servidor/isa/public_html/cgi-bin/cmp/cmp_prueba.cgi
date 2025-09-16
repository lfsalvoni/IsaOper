#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(E:/Servidor/isa/modulos);

use CGI;
use Std::Config;
use CGI::Carp qw(fatalsToBrowser);
print "Content-type: text/html\n\n";
use warnings;
use MIME::Base64;

####my $filename = "E:/Servidor/isa/public_html/cgi-bin/cmp/arch1.txt";
my $ruta_archivo = "E:/Servidor/isa/public_html/imagenes/ar/PruebaWeb_$$.txt";

my $str = <<END;
Hola Mundo!!!!. 
Esto es una prueba para todo el Mundo ISA!!! 
END
  
open(FH, '>', $ruta_archivo) or die $!;
binmode(FH);
print FH $str;
close(FH);
 

print "\nDestino -->" . $ruta_archivo;
			
