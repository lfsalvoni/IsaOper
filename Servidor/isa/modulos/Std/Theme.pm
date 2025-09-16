#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	THEME
# Ubicación:			STD
# Descripción: 			Archivo de configuración de Estilos
# Version:				1.00
# Fecha de Release:		11 de Agosto de 2007
# Autor:				Diego Arcusin
##############################################################################
package Std::Theme;

#-----------------------------------------------------------------------------
# Definición de URLS
#-----------------------------------------------------------------------------
$urltheme	= '/std';
$urlgrafs 		= $urltheme . '/grafs';
$urlbotones		= $urlgrafs . '/botones';
$urlsolapas		= $urlgrafs . '/solapas';

#-----------------------------------------------------------------------------
# Definición de Archivo CSS Default
#-----------------------------------------------------------------------------
$hojacssdefault		= "/share/estilos.css";


#-----------------------------------------------------------------------------
# Definición de LOGO
#-----------------------------------------------------------------------------
$isalogo		= "/share/grafs/logo.gif";

#-----------------------------------------------------------------------------
# Definición de Estilos
#-----------------------------------------------------------------------------
#=== Objetos de Formularios
$EstiloInputform		= "campodetextoform";
$EstiloTextoNormal		= "textonormalnegro";
$EstiloTextoRojo		= "mensajeerror"; 
$EstiloTextoVerde		= "mensajeok"; 
$EstiloEnlace			= "linknormalnegro";
$EstiloBoton			= "botonform";
$EstiloOption			= "optionbuttonform";

#=== Celdas <td>
$EstiloCeldaTituloNumero = "celdatitulonumero";
$EstiloCeldaTituloTexto	 = "celdatitulotexto";
$EstiloCeldaTituloTextoChico	= "celdatitulotextochico";

$EstiloCeldaNumero 		= "celdanumero";
$EstiloCeldaTexto	 	= "celdatexto";

$EstiloCeldaNumeroChico	= "celdanumerochico";
$EstiloCeldaTextoChico	= "celdatextochico";

$EstiloCeldaTotalNumero = "celdanumerogris";
$EstiloCeldaTotalTexto	= "celdatextogris";

$EstiloCeldaNumeroGris 	= "celdanumerogris";
$EstiloCeldaTextoGris	= "celdatextogris";

$EstiloCeldaNumeroAmarillo	= "celdanumeroamarillo";
$EstiloCeldaTextoAmarillo	= "celdatextoamarillo";

$EstiloCeldaNumeroRojo	= "celdanumerorojo";
$EstiloCeldaTextoRojo	= "celdatextorojo";
$EstiloCeldaTextoRojo1	= "celdatextoRojo1";
$EstiloCeldaNumeroRojo1	= "celdanumerorojo1";

$EstiloCeldaNumeroVerde = "celdanumeroverde";
$EstiloCeldaTextoVerde	= "celdatextoverde";


$EstiloCeldaNumeroResaltado	= "celdanumeroresaltado";
$EstiloCeldaTextoResaltado	= "celdatextoresaltado";

$EstiloCeldaTextoResaltadoRojo	= "celdatextoresaltadoRojo";
$EstiloCeldaNroResaltadoRojo = "celdanumeroresaltadorojo";


$EstiloCeldaNumeroChicoResaltado= "celdanumerochicoresaltado";
$EstiloCeldaTextoChicoResaltado	= "celdatextochicoresaltado";

$EstiloCeldaAcciones		= "celdaacciones";

$EstiloImgBotoneraAcciones	= "imgbotoneraacciones";

$EstiloSolapa	= "solapa";
$EstiloSolapaSelected	= "solapaselected";


#-----------------------------------------------------------------------------
# BOTONES
#-----------------------------------------------------------------------------
$botonagregargde  		= $urlbotones . "/botagregargde.gif";
$botonajustargde  		= $urlbotones . "/botajustargde.gif";
$botonajustargdeinhab	= $urlbotones . "/ajustarnohabilit.gif";
$botoneditargde  		= $urlbotones . "/boteditargde.gif";
$botoneditargdeinhab	= $urlbotones . "/editarnohabilit.gif";
$botoneliminargdeinhab	= $urlbotones . "/borrarnohabilit.gif";
$botoneliminargde  		= $urlbotones . "/boteliminargde.gif";
$botonconsultargde		= $urlbotones . "/botconsultargde.gif";
$botonimprimirgde 		= $urlbotones . "/botimprimirgde.gif";
$botoneliminar 			= $urlbotones . "/borrar.gif";
$botoneliminarinhab		= $urlbotones . "/boteliminarinhab.gif";
$botonconsultar  		= $urlbotones . "/consultar.gif";
$botoneditar  			= $urlbotones . "/editar.gif";
$botoneditarinhab  		= $urlbotones . "/boteditarinhab.gif";
$botonajustar  			= $urlbotones . "/botajustar.gif";
$botonajustarinhab  	= $urlbotones . "/botajustarinhab.gif";
$botondevolver			= $urlbotones . "/devolver.gif";
$botondevolvergde  		= $urlbotones . "/botondevolvergde.gif";
$botondevolvergdeinhab	= $urlbotones . "/botondevolvergdenohabilit.gif";

$botonhelp				= $urlbotones . "/bothelp.gif";
$botonadd				= $urlbotones . "/botadd.gif";
$botoncomentario		= $urlbotones . "/botcomentario.gif";
$botoncheckcont			= $urlbotones . "/botcheckcont.gif";

$botonagregarpuertogde  	 = $urlbotones . "/botagregarpuertogde.gif";
$botonagregarpuertogdeinhab	 = $urlbotones . "/botagregarpuertogdeinhab.gif";
$botoneditarpuertogde  		 = $urlbotones . "/boteditarpuertogde.gif";
$botoneditarpuertogdeinhab	 = $urlbotones . "/boteditarpuertogdeinhab.gif";
$botoneliminarpuertogdeinhab = $urlbotones . "/boteliminarpuertogdeinhab.gif";
$botoneliminarpuertogde  	 = $urlbotones . "/boteliminarpuertogde.gif";
$botonagregarpuerto  	 	 = $urlbotones . "/botagregarpuerto.gif";
$botoneditarpuerto  		 = $urlbotones . "/boteditarpuerto.gif";
$botoneditarpuertoinhab	 	 = $urlbotones . "/boteditarpuertoinhab.gif";
$botoneliminarpuertoinhab	 = $urlbotones . "/boteliminarpuertoinhab.gif";
$botoneliminarpuerto	  	 = $urlbotones . "/boteliminarpuerto.gif";
$botoneliminarpuerto	  	 = $urlbotones . "/boteliminarpuerto.gif";
$botonasociarfacturagde	    	 = $urlbotones . "/asociarfactura.gif";
$botonasociarfactura	    	 = $urlbotones . "/iconoasociarfactura.gif";

$botonvistaitemsgde  		 = $urlbotones . "/botvistaitemsgde.gif";
$botonvistaecogde  			 = $urlbotones . "/botvistaecogde.gif";
# Ver factura asociada a OC
$botonfacturaasociadaOC  			= $urlbotones . "/botfacturaasociadaOC.gif";
$botonfacturaasociadaOCinhab  		= $urlbotones . "/botfacturaasociadaOCinhab.gif";


# Nominar
$botonnominargde  		= $urlbotones . "/botnominargde.gif";
$botonnominar	  		= $urlbotones . "/botnominar.gif";
$botonnominargdeinhab  	= $urlbotones . "/botnominargdeinhab.gif";
$botonnominarinhab	  	= $urlbotones . "/botnominarinhab.gif";
# Descartar
$botondescartargde  	= $urlbotones . "/botdescartargde.gif";
$botondescartar	  		= $urlbotones . "/botdescartar.gif";
$botondescartargdeinhab = $urlbotones . "/botdescartargdeinhab.gif";
$botondescartarinhab	= $urlbotones . "/botdescartarinhab.gif";
# Proformar
$botonproformargde  	= $urlbotones . "/botproformargde.gif";
$botonproformar	  		= $urlbotones . "/botproformar.gif";
$botonproformargdeinhab = $urlbotones . "/botproformargdeinhab.gif";
$botonproformarinhab 	= $urlbotones . "/botproformarinhab.gif";
# Submitted
$botonsubmitirgde 	 	= $urlbotones . "/botsubmittedgde.gif";
$botonsubmitir	  		= $urlbotones . "/botsubmitted.gif";
$botonsubmitirgdeinhab = $urlbotones . "/botsubmittedgdeinhab.gif";
$botonsubmitirinhab 	= $urlbotones . "/botsubmittedinhab.gif";
# Valorizar
$botonvalorizar 	 	= $urlbotones . "/botvalorizar.gif";
$botonvalorizarinhab 	= $urlbotones . "/botvalorizarinhab.gif"; 

# Cerrar
$botoncerrargde  		= $urlbotones . "/botcerrargde.gif";
$botoncerrar	  		= $urlbotones . "/iconocerrar.gif";
$botoncerrargdeinhab  	= $urlbotones . "/cerrarnohabilit.gif";
$botoncerrarinhab	  	= $urlbotones . "/iconocerrarnohabilit.gif";

# Imprimir
$botonimprimirproformagde	  	= $urlbotones . "/botimprimirproformagde.gif";
$botonimprimirproforma	  		= $urlbotones . "/botimprimirproforma.gif";
$botonimprimirproformagdeinhab 	= $urlbotones . "/botimprimirproformagdeinhab.gif";
$botonimprimirproformainhab 	= $urlbotones . "/botimprimirproformainhab.gif";
$botonimprimirnd		  		= $urlbotones . "/iconosolvigentes.gif";
$botonimprimirndinhab	  		= $urlbotones . "/iconosolvigentesinhab.gif";
# Generar OC
$botongenerarocgde	  			= $urlbotones . "/botgenerarocgde.gif";
$botongeneraroc	  				= $urlbotones . "/botgeneraroc.gif";
$botongenerarocgdeinhab 		= $urlbotones . "/botgenerarocgdeinhab.gif";
$botongenerarocinhab 			= $urlbotones . "/botgenerarocinhab.gif";
# Preliquidar
$botonpreliquidargde	  		= $urlbotones . "/botproformar.gif";
$botonpreliquidar	  			= $urlbotones . "/iconopreliquidar.gif";
$botonpreliquidargdeinhab 		= $urlbotones . "/preliquidarnohablitado.gif";
$botonpreliquidarinhab 			= $urlbotones . "/iconopreliquidarnohabilit.gif";
# Vouchers
$botonvouchergde		  		= $urlbotones . "/botvouchergde.gif";
$botonvoucher		  			= $urlbotones . "/iconovoucher.gif";
$botonvouchergdeinhab 			= $urlbotones . "/botvouchergdenohabilit.gif";
$botonvoucherinhab 				= $urlbotones . "/iconovouchernohabilit.gif";

# Agregar Facturas
$botonaddfacturagde			  		= $urlbotones . "/asociarfacturagde.gif";
$botonaddfactura		  			= $urlbotones . "/iconoasociarfactura.gif";
$botonaddfacturagdeinhab 			= $urlbotones . "/asociarfacturadeinhabilit.gif";
$botonaddfacturainhab 				= $urlbotones . "/iconoasociarfacturanohabilit.gif";
# Agregar NC
$botonaddnc				= $urlbotones . "/icononotasdecredito.gif";
$botonaddncinhab		= $urlbotones . "/icononotasdecreditonohabilit.gif";

# Adjuntos
$botonadjuntogde		  		= $urlbotones . "/botadjuntogde.gif";
$botonadjunto		  			= $urlbotones . "/iconoadjuntos.gif";
$botonadjuntogdeinhab 			= $urlbotones . "/botadjuntogdeinhab.gif";
$botonadjuntoinhab 				= $urlbotones . "/iconoadjuntosnohab.gif";

## Pedidos de venta
$botongenerarpedidosgde			  		= $urlbotones . "/generarpedidos.gif";
$botongenerarpedidos		  			= $urlbotones . "/iconogenerarpedidos.gif";
$botongenerarpedidosgdeinhab 			= $urlbotones . "/generarpedidosnohabilit.gif";
$botongenerarpedidosinhab 				= $urlbotones . "/iconogenerarpedidosnohabilit.gif";

$botoncancelarpedidosinhab				= $urlbotones . "/iconocancelarpedidosnohabilit.gif";
$botoncancelarpedidos		  			= $urlbotones . "/iconocancelarpedidos.gif";
$botoncancelarpedidosgde	 			= $urlbotones . "/cancelarpedidos.gif";
$botoncancelarpedidosgdeinhab 			= $urlbotones . "/cancelarpedidosnohabilit.gif";

###Acuerdos Comerciales
$botonasociarclientegde					= $urlbotones . "/asociarCliente.gif";
$botonaagregarreglagde					= $urlbotones . "/botonagregarRegla.gif";
$botonaagregarreglagdeinhab				= $urlbotones . "/botonagregarreglainhabit.gif";
$botonasociarclientegdeinhab			= $urlbotones . "/botonasociarClienteinhabit.gif";

### Reclamos y aprobaciones de comprobantes de proveedores
$botonreclamogde					= $urlbotones . "/botreclamogde.gif";
$botonaaprobargde					= $urlbotones . "/botaprobargde.gif";
$botonareclamogdeinhab				= $urlbotones . "/botreclamogdeinhab.gif";
$botonquitarreclamo					= $urlbotones . "/botcancelreclamo.gif";																
$botonaprobargdeinhab				= $urlbotones . "/botaprobargdeinhab.gif";

$botonreclamo						= $urlbotones . "/botreclamo.gif";
$botonaaprobar						= $urlbotones . "/botaprobar.gif";
$botondesaprobar					= $urlbotones . "/botdesaprobar.gif";
$botonareclamoinhab					= $urlbotones . "/botreclamoinhab.gif";
$botonaprobarinhab					= $urlbotones . "/botaprobarinhab.gif";


$botonrevisadogde  					= $urlbotones . "/botonrevisadogde.gif";
$botonrevisadogdeinhab				= $urlbotones . "/botonrevisadogdeinhab.gif";

$botonasociarocgde  				= $urlbotones . "/botonasociarocgde.gif";
$botonasociarocgdeinhab				= $urlbotones . "/botonasociarocgdeinhab.gif";
#-----------------------------------------------------------------------------
# HELPERS
#-----------------------------------------------------------------------------
$iconocalendario			= $urlbotones . "/calendario.gif";
$iconocalculadora			= $urlbotones . "/calculadora.gif";

#-----------------------------------------------------------------------------
# SOLAPAS
#-----------------------------------------------------------------------------
$grafsolapaizq			= $urlsolapas . "/izquierda.gif";
$grafsolapader			= $urlsolapas . "/derecha.gif";
$grafsolapabaseder		= $urlsolapas . "/basederecha.gif";
$grafsolapabaseizq		= $urlsolapas . "/baseizquierda.gif";
$grafsolapapixel		= $urlsolapas . "/pixel.gif";
$grafsolapapuntonegro	= $urlsolapas . "/puntonegro.gif";


#-----------------------------------------------------------------------------
# OTRAS IMAGENES
#-----------------------------------------------------------------------------
$imgtransparente		= $urlgrafs	. "/transparente.gif";


1;
